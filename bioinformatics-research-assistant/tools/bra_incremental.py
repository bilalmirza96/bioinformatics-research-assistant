"""Cheap metadata planning. Hash verification and existing approvals remain authoritative."""
from collections import defaultdict
from pathlib import Path

from bra_records import digest, load, local_path


def dependencies(workflow, root=None):
    def normalized(name):
        return (root / name).resolve() if root else Path(name)
    parents, writers = {}, {}
    for node in workflow['nodes']:
        key = node['id']
        direct = set(node.get('depends_on', []))
        for name in [*node.get('inputs', []), *node.get('references', []),
                     node.get('script'), node.get('environment_lock')]:
            if name and normalized(name) in writers:
                direct.add(writers[normalized(name)])
        parents[key] = direct
        for name in node.get('outputs', []):
            writers[normalized(name)] = key
    return parents


def affected(parents, changed):
    result = set(changed)
    for key, dependencies_ in parents.items():
        if dependencies_ & result:
            result.add(key)
    return result


def stamps(root, names):
    """Never read data bytes, follow external inputs or treat a timestamp as proof of identity."""
    result = {}
    for name in dict.fromkeys(names):
        if not name:
            continue
        try:
            stat = local_path(root, name).stat()
            result[name] = [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino]
        except (ValueError, OSError):
            result[name] = None
    return result


def plan(root, workflow):
    if not workflow:
        return {'status': 'not_planned'}
    state = load(root / 'bra/automation-state.json')
    design = load(root / 'bra/design.json')
    settings = design.get('automation', {})
    parents = dependencies(workflow, root)
    previous = state.get('completed', {})
    changed_workflow = state.get('workflow_sha256') not in (None, digest(workflow))
    dirty, stats, history = set(), {}, defaultdict(list)
    for attempt in state.get('attempts', []):
        if attempt.get('status') == 'success' and isinstance(attempt.get('seconds'), (int, float)):
            history[attempt['node']].append(attempt['seconds'])
    rows = []
    for node in workflow['nodes']:
        key = node['id']
        old = previous.get(key, {})
        inputs = [node.get('script'), node.get('environment_lock'), *node.get('inputs', []),
                  *node.get('references', []), 'bra/intake.json', 'bra/design.json', 'bra/question.json']
        outputs = node.get('outputs', [])
        names = [n for n in inputs + outputs if n]
        stats.update(stamps(root, [n for n in names if n not in stats]))
        baseline = old.get('file_metadata', {})
        changes = [n for n in names if n in baseline and stats[n] != baseline[n]]
        if changed_workflow:
            action = 'review_workflow_change'
        elif not old:
            action = 'pending'
        elif (changes or set(old.get('output_hashes', {})) != set(outputs)
              or any(stats.get(n) is None for n in outputs)):
            action = 'verify_changes'
        elif parents[key] & dirty:
            action = 'review_upstream'
        elif settings.get('immutable_environment') is not True:
            action = 'review_environment'
        else:
            action = 'verify_before_reuse'
        if action != 'verify_before_reuse':
            dirty.add(key)
        seconds = history[key][-1] if history[key] else None
        rows.append({'id': key, 'action': action, 'dependencies': sorted(parents[key]),
                     'metadata_changes': changes, 'last_success_seconds': seconds,
                     'known_input_bytes': sum(stats[n][0] for n in set(node.get('inputs', [])) if stats.get(n)),
                     'unknown_inputs': [n for n in node.get('inputs', []) if not stats.get(n)]})
    budget = settings.get('max_wall_seconds')
    remaining = max(0, budget - state.get('wall_seconds', 0)) if isinstance(budget, (int, float)) else None
    return {'nodes': rows, 'remaining_wall_seconds': remaining,
            'prior_seconds_for_flagged_steps': sum(r['last_success_seconds'] or 0 for r in rows if r['id'] in dirty),
            'steps_without_timing': sorted(k for k in dirty if not history[k]),
            'byte_verification': False, 'execution': False,
            'limits': 'Metadata suggests priorities only. Missing estimates are unknown. Reuse requires the existing fingerprint, output and environment checks.'}
