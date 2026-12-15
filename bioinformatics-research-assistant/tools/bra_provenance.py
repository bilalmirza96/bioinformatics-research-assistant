"""Connect recorded inputs, executions, results and claims; optionally verify recorded file bytes."""
from pathlib import Path

from bra_records import digest, file_hash, load, local_path, project


def graph(root, verify=False):
    root = project(root)
    nodes, edges, warnings = {}, set(), []

    def add(identifier, kind, **attributes):
        nodes.setdefault(identifier, {'id': identifier, 'kind': kind}).update(attributes)
        return identifier

    def artifact(name, expected=None):
        identifier = add('file:' + name, 'file', path=name)
        if expected:
            versions = nodes[identifier].setdefault('recorded_hashes', [])
            if expected not in versions:
                versions.append(expected)
        return identifier

    for path in sorted((root / 'bra/runs').glob('*.json')):
        receipt = load(path)
        if not isinstance(receipt, dict) or not receipt.get('script') or not receipt.get('id'):
            continue
        run = add('run:' + receipt['id'], 'run', receipt=str(path.relative_to(root)),
                  exit_status=receipt.get('exit_status'), environment=receipt.get('interpreter'),
                  packages=receipt.get('packages'), command=receipt.get('command'))
        edges.add((artifact(receipt['script'], receipt.get('script_sha256')), run))
        for item in receipt.get('inputs', []):
            edges.add((artifact(item['path'], item.get('sha256')), run))
        for item in receipt.get('outputs', []):
            edges.add((run, artifact(item['path'], item.get('sha256'))))
    state = load(root / 'bra/automation-state.json')
    from bra_incremental import dependencies
    workflow = load(root / 'bra/workflow.json')
    if workflow and digest(workflow) == state.get('workflow_sha256'):
        for child, parents in dependencies(workflow, root).items():
            for parent in parents:
                if child in state.get('completed', {}) and parent in state['completed']:
                    edges.add(('workflow:' + parent, 'workflow:' + child))
    for node_id, record in state.get('completed', {}).items():
        run = add('workflow:' + node_id, 'workflow_node', fingerprint=record.get('fingerprint'))
        for name, sha in record.get('input_hashes', {}).items():
            edges.add((artifact(name, sha), run))
        for name, sha in record.get('output_hashes', {}).items():
            edges.add((run, artifact(name, sha)))
        for receipt in record.get('receipts', []):
            edges.add((run, add('run:' + receipt, 'run')))
    registry = load(root / 'Reports/OMICS_RESULTS_REGISTRY.json')
    for key, item in registry.get('results', {}).items():
        current = item.get('current', {})
        result = add('result:' + key, 'result', status=current.get('status'), script=current.get('script'))
        if current.get('source_file'):
            edges.add((artifact(current['source_file']), result))
        else:
            warnings.append(f'Result {key} has no recorded source_file; lineage is incomplete')
        if current.get('script'):
            edges.add((artifact(current['script']), result))
    evidence = load(root / 'bra/evidence.json')
    for source in evidence.get('sources', []):
        sid = add('evidence:' + source['id'], 'evidence_source', citation=source.get('citation'),
                  study=source.get('study'), evidence_type=source.get('evidence_type'))
        if source.get('local_path'):
            edges.add((artifact(source['local_path'], source.get('sha256')), sid))
        if source.get('pmid'):
            edges.add((add('pmid:' + str(source['pmid']), 'publication'), sid))
    for claim in evidence.get('claims', []):
        cid = add('claim:' + claim['id'], 'claim', observation=claim.get('observation'),
                  interpretation=claim.get('interpretation'), ceiling=claim.get('ceiling'))
        if claim.get('taxonomy_id') and claim.get('taxonomy_version'):
            ref = f"taxonomy:{claim['taxonomy_version']}:{claim['taxonomy_id']}"
            edges.add((add(ref, 'taxonomy_state'), cid))
        if claim.get('discovery_run') and claim.get('local_id'):
            base = f"results/discovery/{claim['discovery_run']}"
            finding = add(f"discovery:{claim['discovery_run']}:{claim['local_id']}", 'local_finding')
            edges.add((artifact(base + '/frozen.json'), finding))
            edges.add((finding, cid))
            if claim.get('discovery_review'):
                edges.add((artifact(base + '/review-' + claim['discovery_review'] + '.json'), cid))
        for key in claim.get('result_ids', []):
            rid = 'result:' + key
            if rid not in nodes:
                warnings.append(f'Claim {claim["id"]} references missing result {key}')
            edges.add((add(rid, 'result'), cid))
        for sid in claim.get('support', []) + claim.get('contradictions', []):
            edges.add((add('evidence:' + sid, 'evidence_source'), cid))
        if claim.get('report_path'):
            edges.add((cid, artifact(claim['report_path'])))
    if verify:
        for node in nodes.values():
            if node['kind'] != 'file':
                continue
            try:
                # External paths in historical receipts are reported, never read implicitly.
                path = local_path(root, node['path'])
                sha = file_hash(path)
                node.update(current_sha256=sha, verification='matches_recorded_version' if sha in node.get('recorded_hashes', [])
                            else 'changed_or_unpinned')
            except (OSError, ValueError) as exc:
                node.update(verification='not_verified', reason=str(exc))
    return {'schema': 1, 'nodes': list(nodes.values()),
            'edges': [{'from': a, 'to': b} for a, b in sorted(edges)], 'warnings': warnings,
            'verified_bytes': verify,
            'limit': 'Recorded lineage only; incomplete declarations cannot establish complete dependencies or independent replication.'}


def impact(root, changed):
    data = graph(root)
    seeds = {x if x.startswith(('file:', 'result:', 'evidence:', 'run:', 'claim:', 'workflow:',
                                'pmid:', 'taxonomy:', 'discovery:')) else 'file:' + x for x in changed}
    children = {}
    for edge in data['edges']:
        children.setdefault(edge['from'], set()).add(edge['to'])
    affected, pending = set(seeds), list(seeds)
    while pending:
        for child in children.get(pending.pop(), ()):
            if child not in affected:
                affected.add(child)
                pending.append(child)
    known = {n['id'] for n in data['nodes']}
    return {'changed': sorted(seeds), 'affected': sorted(affected & known), 'untracked': sorted(seeds - known),
            'claims_to_reconsider': sorted(x for x in affected if x.startswith('claim:')),
            'action': 'Review affected claims and rerun only invalidated dependencies when authorized; no artifacts are deleted.',
            'automatic_deletion': False}


def node_fingerprint(root, node, workflow, deadline=None):
    design = load(root / 'bra/design.json')
    read_roots = design.get('automation', {}).get('read_roots', [])
    if not isinstance(read_roots, list) or any(not isinstance(p, str) or not Path(p).is_absolute() for p in read_roots):
        raise ValueError('automation.read_roots must be explicit absolute directories when external data is used')
    allowed = [root.resolve(), *(Path(p).expanduser().resolve() for p in read_roots)]
    names = [node['script'], node['environment_lock'], *node['inputs'], *node.get('references', [])]
    hashes = {}
    for name in dict.fromkeys(names):
        path = (root / name).resolve()
        if not any(path.is_relative_to(base) for base in allowed):
            raise ValueError(f'Input outside approved read roots: {name}')
        hashes[name] = file_hash(path, deadline)
    # Explicit parameter/argument, reference, script, data and lockfile content participate.
    signature = {'node': node, 'files': hashes, 'recipe_sha256': workflow['recipe_sha256'],
                 'scientific_design': {k: v for k, v in design.items() if k != 'automation'},
                 'question': load(root / 'bra/question.json'), 'intake': load(root / 'bra/intake.json'),
                 'workflow_sha256': digest(workflow)}
    return digest(signature), hashes
