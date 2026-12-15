"""Project-local decisions and biological links derived from existing BRA records."""
from bra_records import digest, load, project, utc

KINDS = ('annotation', 'interpretation', 'limitation', 'method', 'preference', 'reviewer', 'decision')


def remember(data, entries):
    if not isinstance(entries, list):
        raise ValueError('memory must be a list')
    if not entries:
        return
    history = data.setdefault('memory', [])
    current = {r['id']: r for r in history}
    for item in entries:
        if not isinstance(item, dict) or item.get('kind') not in KINDS:
            raise ValueError('Unknown scientific memory kind')
        if not all(isinstance(item.get(k), str) and item[k].strip() for k in ('id', 'text', 'source')):
            raise ValueError('A memory needs id, text and source')
        for field in ('support', 'contradictions', 'alternatives', 'result_ids'):
            if not isinstance(item.get(field, []), list) or any(not isinstance(v, str) for v in item.get(field, [])):
                raise ValueError(f'{field} must contain a list of identifiers or labels')
        supplied = {k: v for k, v in item.items() if k not in ('revision', 'recorded_at')}
        previous = current.get(item['id'])
        if previous:
            old = {k: v for k, v in previous.items() if k not in ('revision', 'recorded_at')}
            if supplied == old:
                continue
            if supplied.get('supersedes') != previous['revision']:
                raise ValueError('Preserve the current decision by citing its revision in supersedes')
            if previous.get('frozen') is True:
                raise ValueError('Frozen memory is retained. Record a separate proposal under a new ID.')
        elif 'supersedes' in supplied:
            raise ValueError('No previous revision for this memory')
        row = dict(supplied, revision=digest(supplied), recorded_at=utc())
        current[row['id']] = row
        history.append(row)


def recall(root, evidence=None):
    root = project(root)
    if evidence is None:
        evidence = load(root / 'bra/evidence.json')
    current = {r['id']: r for r in evidence.get('memory', [])}
    claims = evidence.get('claims', [])
    state = load(root / 'bra/automation-state.json')
    attempts = {}
    for item in state.get('attempts', []):
        if item.get('node'):
            attempts[item['node']] = {k: item.get(k) for k in ('status', 'end', 'exit_status')}
    from bra_maintenance import affected_sources
    sources = {s['id']: s for s in evidence.get('sources', [])}
    changed = affected_sources(root, evidence)
    return {'current': list(current.values()), 'method_history': attempts,
            'reviewed_sources': list(sources),
            'affected_memory': [r['id'] for r in current.values() if r['source'] in changed
                                or changed.intersection(r.get('support', []) + r.get('contradictions', []))],
            'decisions': [{k: c[k] for k in ('id', 'status', 'decision', 'alternatives', 'taxonomy_id',
                                             'taxonomy_version', 'tissue', 'ceiling', 'discovery_run', 'local_id') if k in c}
                          for c in claims if c.get('decision') or c.get('taxonomy_id') or c.get('discovery_run')],
            'reconsider': [c['id'] for c in claims if c.get('contradictions') or changed.intersection(c.get('support', []))],
            'limits': 'Local history only. A process exit records execution, never scientific validity or authorization.'}


def graph(root, source=None, focus=None, tissue=None):
    from bra_taxonomy import catalog_path, _lookup
    from bra_taxonomy_index import index, canonical, edition_conflict
    from bra_taxonomy_review import ORGANS, scope, context_tissue
    root = project(root)
    data = load(root / 'bra/evidence.json')
    site = canonical(tissue or context_tissue(root))
    site = ORGANS.get(site, site)
    catalog, _, states, _, _ = index(catalog_path(source))
    version = catalog['version']
    if edition_conflict(catalog):
        return {'version': version, 'site': site or None, 'nodes': [], 'edges': [],
                'gaps': ['Catalog content differs from the bundled edition with this version. Review the pin.']}
    nodes, edges, gaps = {}, set(), []

    def node(kind, value, **details):
        identifier = f'{kind}:{value}'
        nodes.setdefault(identifier, {'id': identifier, 'kind': kind, 'label': value}).update(details)
        return identifier

    def link(a, relation, b):
        edges.add((a, relation, b))

    def context(owner, row):
        for key in ('tissue', 'cancer_type', 'metastatic_site', 'niche', 'species'):
            value = row.get(key)
            if isinstance(value, str) and value.strip():
                value = canonical(value)
                if key in ('tissue', 'metastatic_site'):
                    value = ORGANS.get(value, value)
                link(owner, key, node('tissue' if key == 'metastatic_site' else key, value))

    selected = set(states)
    if focus:
        resolved = _lookup(focus, source, site)
        selected = {hit['id'] for hit in resolved['matches']}
        if not selected:
            gaps.append(resolved['gap'])
    for key in sorted(selected):
        lineage, s = states[key]
        sid = node('state', key, label_text=s.get('label'), site_fit=scope(key, site, catalog),
                   role=s.get('assign'), version=version)
        if s.get('identity'):
            parent = node('identity', s['identity'])
            link(sid, 'has_identity', parent)
            link(parent, 'in_lineage', node('lineage', lineage))
        organ = key.partition('@')[2].split('~')[0]
        if organ:
            link(sid, 'reference_tissue', node('tissue', organ))
        if s.get('programme'):
            link(sid, 'associated_programme', node('programme', s['programme']))
        for syn in s.get('comparators', []):
            link(sid, 'distinct_from', node('population', syn['source'] + ' / ' + syn['state']))
        for entry in [s.get('type_specimen') or {}, *s.get('gene_sources', [])]:
            if entry.get('pmid'):
                link(sid, 'cites', node('pmid', str(entry['pmid'])))
        for tier, genes in s.get('marker_evidence', {}).items():
            for gene in genes:
                link(sid, 'marker_evidence_' + tier, node('gene', gene))
    sources = {s['id']: s for s in data.get('sources', [])}
    history = recall(root, data)
    for kind, row in [('claim', c) for c in data.get('claims', [])] + [
            ('memory', m) for m in history['current']]:
        key = row.get('taxonomy_id')
        if focus and key not in selected:
            continue
        flagged = history['reconsider' if kind == 'claim' else 'affected_memory']
        cid = node(kind, row['id'], status=row.get('status'), reconsider=row['id'] in flagged,
                   decision=row.get('decision', row.get('text')))
        if kind == 'memory':
            link(cid, 'recorded_from', node('evidence' if row['source'] in sources else 'record', row['source']))
        context(cid, row)
        if row.get('discovery_run') and row.get('local_id'):
            local = node('discovery', f"{row['discovery_run']}:{row['local_id']}")
            link(cid, 'observed_in', local)
            if key in selected and row.get('taxonomy_version') == version:
                link(local, 'compared_with', node('state', key))
        if key:
            if key in selected and row.get('taxonomy_version') == version:
                link(cid, 'references', node('state', key))
            else:
                gaps.append(f'{cid} has an unmatched or unpinned taxonomy reference')
        for alt in row.get('alternatives', []):
            link(cid, 'alternative', node('interpretation', alt))
        for field in ('support', 'contradictions'):
            for source_id in row.get(field, []):
                doc = sources.get(source_id, {})
                ref = node('evidence', source_id, citation=doc.get('citation'))
                link(cid, field, ref)
                context(ref, doc.get('context', {}))
                if doc.get('pmid'):
                    link(ref, 'publication', node('pmid', str(doc['pmid'])))
        for result in row.get('result_ids', []):
            link(cid, 'based_on', node('result', result))
    return {'version': version, 'site': site or None, 'nodes': list(nodes.values()),
            'edges': [{'from': a, 'relation': r, 'to': b} for a, r, b in sorted(edges)],
            'gaps': gaps, 'limit': 'Documented associations only. A shared marker or tissue does not establish equivalence.'}
