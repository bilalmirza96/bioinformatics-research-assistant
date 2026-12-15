"""Local bounded execution via BRA's existing registry runner. Preview is the default.

Not a sandbox: network, memory, GPU and financial limits require a host-enforced backend.
No remote launch, package installation, scientific decision change or automatic model repair.
"""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from bra_records import digest, file_hash, load, local_path, locked, project, save, utc
from bra_provenance import node_fingerprint
from bra_workflow import status
from bra_incremental import affected as downstream_nodes, dependencies, stamps


def preview(root):
    root = project(root)
    view = status(root)
    if view['status'] == 'not_planned':
        return view
    design = load(root / 'bra/design.json')
    envelope = design.get('automation', {})
    reasons = []
    if os.name != 'posix':
        reasons.append('Local bounded execution currently supports POSIX hosts only')
    if view['gaps']:
        reasons.append('Workflow bindings are incomplete')
    if envelope.get('workflow_sha256') != view['workflow_sha256']:
        reasons.append('The existing design must include the exact workflow hash in automation.workflow_sha256')
    seconds = envelope.get('max_wall_seconds')
    if not isinstance(seconds, (int, float)) or isinstance(seconds, bool) or not 0 < seconds <= 604800:
        reasons.append('Choose a positive local wall-time budget no greater than seven days')
    attempts = envelope.get('max_attempts_per_node', 1)
    if type(attempts) is not int or not 1 <= attempts <= 3:
        reasons.append('Use one to three attempts per node; default is one')
    retries = envelope.get('transient_exit_codes', [])
    if not isinstance(retries, list) or any(type(c) is not int or c <= 0 or c > 255 for c in retries):
        reasons.append('Transient retry codes must be explicit nonzero process exit codes')
    if retries and not envelope.get('retry_reason'):
        reasons.append('Record why the selected exit codes identify transient failures for these scripts')
    if envelope.get('backend', 'local') != 'local':
        reasons.append('Only the local backend is implemented')
    if any(envelope.get(k) is not None for k in ('max_cost', 'max_memory_gb', 'max_gpu_hours', 'network_policy')):
        reasons.append('This backend cannot enforce money, memory, GPU or network limits; use an externally enforced backend')
    return {'status': 'needs_preparation' if reasons else 'prepared_not_authorized',
            'reasons': reasons, 'workflow_sha256': view['workflow_sha256'], 'envelope': envelope,
            'nodes': view['workflow']['nodes'], 'execution': False,
            'incremental': view['incremental'],
            'enforced_limits': ['wall time', 'attempt count', 'approved workflow identity', 'existing BRA execution gates'],
            'not_enforced': ['network isolation', 'memory', 'GPU quota', 'financial cost'],
            'next_action': 'Include the envelope in the existing design approval. Preview never executes scripts.'}


def run(root, execute=False):
    root = project(root)
    readiness = preview(root)
    if not execute:
        return readiness
    if readiness.get('reasons') or readiness['status'] != 'prepared_not_authorized':
        raise ValueError('Workflow is not prepared; inspect workflow preview first')
    # Reuse the existing trusted author approval path; never create an approval here.
    import bra_gate as gate
    checks = gate.check_status(root)
    if checks.hard:
        raise ValueError('Existing project gates prevent execution: ' + '; '.join(checks.hard))
    design_hash = file_hash(root / 'bra/design.json')
    question_hash = file_hash(root / 'bra/question.json')
    workflow = load(root / 'bra/workflow.json')
    envelope = readiness['envelope']
    if digest(workflow) != envelope.get('workflow_sha256'):
        raise ValueError('Workflow changed after preview; execution refused')
    # No in-process approval can turn a changed design into the approved one.
    with locked(root, 'automation'):
        state_path = root / 'bra/automation-state.json'
        state = load(state_path, {'schema': 1, 'completed': {}, 'attempts': [], 'wall_seconds': 0})
        if state.get('workflow_sha256') not in (None, digest(workflow)):
            raise ValueError('Workflow changed since execution; archive the previous state explicitly before a new run')
        if any(a.get('status') == 'running' for a in state.get('attempts', [])):
            raise ValueError('A previous attempt has no terminal record. Verify its process stopped and account for its budget before recovery; do not start a duplicate job')
        state['workflow_sha256'] = digest(workflow)
        parents = dependencies(workflow, root)
        state['status'] = 'running'
        start = time.monotonic()
        initial_wall = state.get('wall_seconds', 0)
        deadline = start + envelope['max_wall_seconds'] - initial_wall

        def checkpoint():
            state['wall_seconds'] = initial_wall + time.monotonic() - start
            save(state_path, state)

        try:
            for node in workflow['nodes']:
                if file_hash(root / 'bra/design.json') != design_hash or file_hash(root / 'bra/question.json') != question_hash:
                    raise ValueError('Question or design changed; dependent execution stopped')
                if digest(load(root / 'bra/workflow.json')) != state['workflow_sha256']:
                    raise ValueError('Workflow changed; execution stopped')
                expected, hashes = node_fingerprint(root, node, workflow, deadline)
                old = state['completed'].get(node['id'])
                if old and old.get('fingerprint') == expected:
                    recorded = old.get('output_hashes', {})
                    valid = set(recorded) == set(node['outputs']) and all(
                        local_path(root, name).is_file() and file_hash(local_path(root, name), deadline) == sha
                        for name, sha in recorded.items())
                    # Reuse requires an explicit declaration of an unchanged immutable environment.
                    if valid and old.get('output_hashes') and envelope.get('immutable_environment') is True:
                        continue
                    if valid and old.get('output_hashes') and envelope.get('immutable_environment') is not True:
                        raise ValueError('Outputs are unchanged but environment immutability is not established; review environment provenance instead of automatically repeating the analysis')
                state['completed'].pop(node['id'], None)
                affected = downstream_nodes(parents, [node['id']])
                for child in affected:
                    state['completed'].pop(child, None)
                state.setdefault('invalidated', []).append({'nodes': sorted(affected), 'reason': 'No reusable execution matches current dependencies', 'at': utc()})
                used = sum(a['node'] == node['id'] and a.get('fingerprint') == expected for a in state['attempts'])
                success = False
                while used < envelope.get('max_attempts_per_node', 1):
                    remaining = envelope['max_wall_seconds'] - (initial_wall + time.monotonic() - start)
                    if remaining <= 0:
                        raise ValueError('Approved wall-time budget exhausted')
                    # The registry runner still checks approval, input contracts, lint and freeze before each script.
                    argv = [sys.executable, str(Path(__file__).with_name('bra_registry.py')), '--root', str(root),
                            'run', node['script'], '--', *node.get('argv', [])]
                    before = {p.stem for p in (root / 'bra/runs').glob('*.json')}
                    prior_files = stamps(root, node['outputs'])
                    attempt = {'node': node['id'], 'fingerprint': expected, 'start': utc(), 'status': 'running'}
                    state['attempts'].append(attempt)
                    attempt_start = time.monotonic()
                    checkpoint()
                    try:
                        proc = subprocess.Popen(argv, cwd=root, start_new_session=True, stdout=sys.stderr, stderr=sys.stderr)
                    except OSError:
                        attempt.update(status='launch_failed', end=utc())
                        checkpoint()
                        raise
                    attempt['pid'] = proc.pid
                    checkpoint()
                    try:
                        code = proc.wait(timeout=remaining)
                    except (subprocess.TimeoutExpired, KeyboardInterrupt):
                        try:
                            os.killpg(proc.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        proc.wait()
                        attempt.update(status='interrupted', end=utc())
                        checkpoint()
                        raise ValueError('Execution interrupted or time budget exhausted; no success recorded')
                    used += 1
                    attempt.update(exit_status=code, status='unverified' if code == 0 else 'failed', end=utc(),
                                   seconds=time.monotonic() - attempt_start)
                    checkpoint()
                    if code == 0:
                        after, _ = node_fingerprint(root, node, workflow, deadline)
                        if after != expected:
                            raise ValueError('Inputs, code or environment lock changed during the run; output reuse refused')
                        outputs = {name: file_hash(local_path(root, name), deadline) for name in node['outputs']}
                        receipts = [load(p) for p in (root / 'bra/runs').glob('*.json') if p.stem not in before]
                        script_rel = local_path(root, node['script']).relative_to(root).as_posix()
                        # Registry snapshots cover results and Reports. Check auxiliary outputs separately.
                        current_files = stamps(root, node['outputs'])
                        tracked = {}
                        for name, sha in outputs.items():
                            relative = local_path(root, name).relative_to(root)
                            if relative.parts[0] in gate.OUTPUT_DIRS:
                                tracked[relative.as_posix()] = sha
                            elif prior_files[name] == current_files[name]:
                                raise ValueError(f'No new output recorded for {name}')
                        receipts = [r for r in receipts if r.get('script') == script_rel and r.get('exit_status') == 0
                                    and r.get('script_sha256') == hashes[node['script']]
                                    and tracked.items() <= {(o['path'], o['sha256']) for o in r.get('outputs', [])}]
                        if not receipts or not outputs:
                            raise ValueError('Completed process lacks a successful BRA receipt or declared outputs')
                        attempt['status'] = 'success'
                        state['completed'][node['id']] = {'fingerprint': expected, 'input_hashes': hashes,
                            'file_metadata': stamps(root, [*hashes, *outputs, 'bra/intake.json',
                                                           'bra/design.json', 'bra/question.json']),
                            'output_hashes': outputs, 'receipts': [r['id'] for r in receipts], 'completed_at': utc()}
                        checkpoint()
                        success = True
                        break
                    if code not in envelope.get('transient_exit_codes', []):
                        break
                    # Never retry against different bytes or parameters.
                    if node_fingerprint(root, node, workflow, deadline)[0] != expected:
                        raise ValueError('Inputs changed after failure; automatic retry refused')
                if not success:
                    raise ValueError(f"Node {node['id']} failed or exhausted its approved attempts; no scientific parameters were changed")
            state['status'] = 'execution_complete_not_scientifically_validated'
        finally:
            if state.get('status') != 'execution_complete_not_scientifically_validated':
                state['status'] = 'stopped_not_complete'
            checkpoint()
        return state
