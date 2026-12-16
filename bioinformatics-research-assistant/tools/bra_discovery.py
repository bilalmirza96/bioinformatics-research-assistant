"""Freeze project discoveries before comparing them to a pinned reference. No automatic relabeling."""
import re

from bra_records import digest, load, local_path, locked, project, save

BASE = 'results/discovery'


def folder(root, run):
    if not isinstance(run, str) or not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}', run):
        raise ValueError('Use a simple discovery run ID')
    return local_path(root, f'{BASE}/{run}')


def strings(values):
    return isinstance(values, list) and bool(values) and all(isinstance(v, str) and v.strip() for v in values)


def record_once(path, payload):
    fingerprint = digest(payload)
    if path.exists():
        old = load(path)
        if old.get('sha256') != fingerprint or digest(old.get('payload')) != fingerprint:
            raise ValueError('Frozen content differs. Keep the old record and use a new ID.')
    else:
        save(path, {'sha256': fingerprint, 'payload': payload})
    return fingerprint


def freeze(root, run, findings, *, source_ids, lineage=None, tissue=None, blinded=False):
    """Persist only discovery outputs. source_ids are study-qualified cohort/participant groups."""
    root = project(root)
    if not strings(source_ids) or not strings(findings.get('studies')) or not findings.get('items'):
        raise ValueError('Record discovery origins, studies and at least one local finding')
    if not strings(findings.get('features_used')):
        raise ValueError('Retain the actual discovery feature list')
    seen = set()
    for item in findings['items']:
        key = item['id']
        if not isinstance(key, str) or not key or key in seen or item['kind'] not in ('population', 'programme'):
            raise ValueError('Use distinct local population or programme IDs')
        seen.add(key)
        if not isinstance(item['markers'], dict) or set(item) - {
                'id', 'kind', 'markers', 'paired_donors', 'cells'}:
            raise ValueError('Keep annotation and reference results separate from the discovery record')
    payload = {'run': run, 'lineage': lineage, 'tissue': tissue, 'origins': sorted(set(source_ids)),
               'blind_declared': blinded is True, 'findings': findings}
    with locked(root, 'discovery'):
        return record_once(folder(root, run) / 'frozen.json', payload)


def frozen(root, run):
    entry = load(folder(root, run) / 'frozen.json')
    if not entry or entry['sha256'] != digest(entry['payload']) or entry['payload']['run'] != run:
        raise ValueError('Discovery record missing or modified. Do not reconstruct it from reference labels.')
    return entry


def marker_profile(observation):
    effects = observation.get('by_study', {})
    directions = [v for v in effects.values() if v != 0]
    if not directions:
        return 'unassessed'
    if min(directions) < 0 < max(directions):
        return 'discordant'
    if len(directions) == 1:
        return 'one_study'
    return 'concordant_positive' if min(directions) > 0 else 'concordant_negative'


def independent_support(entry, item, rows, registry, aliases):
    """Review declared evidence provenance. Marker selection and testing are distinct uses."""
    data = entry['payload']
    origins = {v.strip().casefold() for v in data['origins']}
    studies = {v.strip().casefold() for v in data['findings']['studies']}
    discovery_features = set(data['findings']['features_used'])
    reports = []
    for row in rows:
        if row.get('local_id') != item['id']:
            continue
        flags = []
        if not strings(row.get('origins')) or not strings(row.get('studies')):
            flags.append('missing_origins')
        else:
            if origins.intersection(v.strip().casefold() for v in row['origins']):
                flags.append('shared_cohort_or_donors')
            if studies.intersection(v.strip().casefold() for v in row['studies']):
                flags.append('shared_study')
        if not data['blind_declared']:
            flags.append('discovery_independence_unknown')
        if not registry.get(row.get('result_id'), {}).get('current'):
            flags.append('unregistered_result')
        if row.get('frozen_sha256') != entry['sha256']:
            flags.append('different_or_unpinned_discovery')
        if not row.get('result_id') or row.get('outcome') not in ('supports', 'contradicts', 'inconclusive'):
            flags.append('missing_result_or_outcome')
        if row.get('reference_assigned') is not False:
            flags.append('reference_assignment_or_unknown')
        if row.get('artifact_review') != 'clear':
            flags.append('artifacts_unresolved')
        assignment = row.get('assignment_features')
        measured = row.get('test_features')
        if not strings(assignment) or not strings(measured):
            flags.append('unknown_feature_provenance')
        else:
            def symbol(v):
                return aliases.get(v.strip(), v.strip()).casefold()
            tested = {symbol(v) for v in measured}
            if tested.intersection(symbol(v) for v in assignment):
                flags.append('assignment_test_overlap')
            if len(tested.intersection(symbol(v) for v in item['markers'])) < 3:
                flags.append('limited_marker_support')
        reports.append({'result_id': row.get('result_id'), 'outcome': row.get('outcome'),
                        'flags': flags, 'eligible_for_independent_review': not flags,
                        'discovery_feature_reuse': sorted(discovery_features.intersection(measured or [])),
                        'studies': row.get('studies', []), 'evidence': row})
    return reports


def symbol_map(catalog):
    aliases = catalog.get('symbol_aliases', {})
    known = {gene for group in catalog['lineages'].values() for s in group['states'].values()
             for field in ('genes', 'specific_genes', 'anti_genes') for gene in s.get(field, [])}
    known.update(gene for p in catalog.get('programmes', {}).values() for gene in p['genes'])
    return {key: value for key, value in aliases.items() if key not in known}


def contrast(item, catalog, lineage, tissue, aliases):
    from bra_taxonomy_review import ORGANS, scope
    symbols = {g: aliases.get(g, g) for g in item['markers']}
    observed = set(symbols.values())
    site = (tissue or '').strip().casefold()
    site = ORGANS.get(site, site)
    references = []
    if item['kind'] == 'programme':
        for key, programme in catalog.get('programmes', {}).items():
            references.append((key, programme, programme.get('genes', []), 'unrestricted'))
    else:
        for group, block in catalog['lineages'].items():
            for key, state in block['states'].items():
                if lineage and lineage.casefold() not in (group.casefold(), key.split('.')[0].casefold()):
                    continue
                if state.get('assign') == 'overlay':
                    continue
                fit = scope(key, site, catalog)
                tiers = state.get('marker_evidence', {})
                excluded = {g for tier in ('D', 'X') for g in tiers.get(tier, [])}
                genes = set(state.get('genes', [])) | set(state.get('specific_genes', []))
                references.append((key, state, genes - excluded, fit))
    if not references:
        return [], {}, 'No reference population in the requested scope'
    matches, marker_index = [], {}
    for key, ref, genes, fit in references:
        shared = sorted(observed.intersection(genes))
        counter = sorted(observed.intersection(ref.get('anti_genes', [])))
        for gene in shared:
            marker_index.setdefault(gene, []).append(key)
        ranks = ref.get('marker_evidence', {})
        withheld = sorted(observed.intersection(set(ranks.get('X', [])) | set(ranks.get('D', []))))
        if not shared and not withheld and not counter:
            continue
        context = set(ranks.get('C', []))
        informative = set(shared) - context
        specific = informative.intersection(ref.get('specific_genes', []))
        candidate = (fit != 'other_site' and len(informative) >= 3
                     and (not ref.get('specific_genes') or bool(specific)))
        matches.append({'id': key, 'site': fit, 'shared': shared, 'countermarker_overlap': counter,
                        'withheld_overlap': withheld,
                        'reference_tiers': {g: next((t for t, panel in ranks.items() if g in panel),
                                                   'unreviewed') for g in shared + withheld},
                        'specific_overlap': sorted(specific),
                        'panel_fraction': len(shared) / len(set(genes)) if genes else None,
                        'status': 'candidate_only' if candidate else 'context_only'})
    matches.sort(key=lambda x: (x['status'] != 'candidate_only', -len(x['specific_overlap']),
                                -len(x['shared']), -(x['panel_fraction'] or 0), x['id']))
    return matches, {raw: marker_index.get(symbol, []) for raw, symbol in symbols.items()}, None


def reconcile(root, run, *, catalog=None, validation=(), review='initial', score_inputs=None, return_scores=False, genomic_inputs=None):
    """Call in a separately authorized comparison stage after independent discovery is frozen."""
    root = project(root)
    entry = frozen(root, run)
    scores = evidence = None
    if score_inputs is not None:
        import bra_s6
        if not entry['payload']['findings'].get('expression_sha256'):
            evidence = dict(status='legacy_freeze_unbound', automatic_assignment=False,
                            gap='No bound expression in this freeze. Keep descriptive comparisons only.')
        elif bra_s6.status()['status'] == 'dependency_missing':
            evidence = bra_s6.status()
        else:
            scores, evidence = bra_s6.score(root, run, catalog=catalog, **score_inputs)
    from bra_taxonomy import catalog_path
    from bra_taxonomy_index import edition_conflict, index
    reference = index(catalog_path(catalog))[0]
    if edition_conflict(reference):
        raise ValueError('Catalog content differs from its bundled version. Review the pin before comparison.')
    aliases = symbol_map(reference)
    data = entry['payload']
    validation = list(validation)
    ids = {item['id'] for item in data['findings']['items']}
    if any(row.get('local_id') not in ids for row in validation):
        raise ValueError('A validation result points to a different local finding')
    registry = load(root / 'Reports/OMICS_RESULTS_REGISTRY.json').get('results', {}) if validation else {}
    records = []
    for item in data['findings']['items']:
        matches, marker_index, gap = contrast(item, reference, data['lineage'], data['tissue'], aliases)
        comparisons = independent_support(entry, item, validation, registry, aliases)
        supported = any(r['eligible_for_independent_review'] and r['outcome'] == 'supports' for r in comparisons)
        opposed = any(r['outcome'] == 'contradicts' for r in comparisons)
        candidates = [m for m in matches if m['status'] == 'candidate_only']
        if not data['blind_declared']:
            status = 'independence_unconfirmed'
        elif opposed:
            status = 'conflicting_evidence'
        elif gap:
            status = 'reference_gap'
        elif not item['markers']:
            status = 'insufficient_contrast'
        elif len(candidates) > 1:
            status = 'multiple_candidates'
        elif candidates:
            status = 'reference_candidate'
        elif any(len(m['shared']) >= 3 for m in matches):
            status = 'context_only'
        elif supported and len(item['markers']) >= 3 and not any(
                marker_profile(v) == 'discordant' for v in item['markers'].values()):
            status = 'candidate_extension_for_review'
        else:
            status = 'unresolved'
        project_markers = {g: {'project_pattern': marker_profile(v), 'symbol': aliases.get(g, g),
                               'reference_hits': marker_index.get(g, [])}
                           for g, v in item['markers'].items()}
        records.append({'local_id': item['id'], 'kind': item['kind'], 'status': status,
                        'experimental_competition': (competing_evidence(matches)
                                                     if item['kind'] == 'population' else None),
                        'project_markers': project_markers, 'reference_comparisons': matches,
                        'validation': comparisons, 'reference_gap': gap, 'assigned_reference': None})
    payload = {'run': run, 'frozen_sha256': entry['sha256'], 'catalog_version': reference['version'],
               'catalog_sha256': digest(reference), 'review': review, 'records': records,
               'proposals': [r['local_id'] for r in records if r['status'] == 'candidate_extension_for_review'],
               'limits': 'Overlap and recurrence are descriptive. External support is declared. No novelty, replication or assignment is certified.'}
    if genomic_inputs is not None:
        from bra_malignancy import bound_genomics
        payload['genomics'] = bound_genomics(entry, **genomic_inputs)
    if evidence is not None:
        if scores is not None and (evidence['catalog_sha256'] != payload['catalog_sha256']
                                   or evidence['frozen_sha256'] != entry['sha256']):
            raise ValueError('Reference or discovery changed while scoring')
        payload['s6'] = evidence
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}', review):
        raise ValueError('Use a simple review ID')
    with locked(root, 'discovery'):
        record_once(folder(root, run) / f'review-{review}.json', payload)
    return (payload, scores) if return_scores else payload


def status(root):
    root = project(root)
    runs = []
    for path in sorted((root / BASE).glob('*/frozen.json')):
        run = path.parent.name
        try:
            entry = frozen(root, run)
        except (ValueError, OSError, KeyError, TypeError):
            runs.append({'run': run, 'status': 'frozen_record_unavailable'})
            continue
        reviews = []
        for file in sorted(path.parent.glob('review-*.json')):
            try:
                row = load(file)
                body = row['payload']
                if row['sha256'] != digest(body) or body['frozen_sha256'] != entry['sha256']:
                    raise ValueError('Review mismatch')
            except (ValueError, OSError, KeyError, TypeError):
                reviews.append({'file': file.name, 'status': 'review_record_mismatch'})
                continue
            reviews.append({'review': body['review'], 'catalog_version': body['catalog_version'],
                            'genomic_review': 'genomics' in body,
                            's6': body.get('s6', {}).get('status', 'not_requested'),
                            'proposals': body['proposals'],
                            'unresolved': [r['local_id'] for r in body['records']
                                           if r['status'] not in ('reference_candidate', 'candidate_extension_for_review')]})
        runs.append({'run': run, 'sha256': entry['sha256'], 'blind_declared': entry['payload']['blind_declared'],
                     'reviews': reviews})
    return {'runs': runs, 'automatic_adoption': False, 'execution': False}


def competing_evidence(matches):
    """Summarize eligible alternatives. Countermarkers are review flags, never vetoes."""
    groups = {}
    for row in matches:
        if row['status'] != 'candidate_only':
            continue
        group = row['id'].split('.')[0]
        evidence = {g for g in row['shared'] if row['reference_tiers'].get(g) not in ('C', 'D', 'X')}
        groups.setdefault(group, []).append((row, evidence))
    alternatives = []
    for group, rows in groups.items():
        others = set().union(*(genes for key, values in groups.items() if key != group
                               for _, genes in values))
        def rank(pair):
            row, genes = pair
            return len(genes - others), len(row['specific_overlap']), len(genes)
        best = max(map(rank, rows))
        leaders = [(r, g) for r, g in rows if rank((r, g)) == best]
        alternatives.append({'group': group, 'states': sorted(r['id'] for r, _ in leaders),
                             'distinct_support': sorted(set().union(*(g - others for _, g in leaders))),
                             'shared_support': sorted(set().union(*(g & others for _, g in leaders))),
                             'countermarkers_for_review': sorted(set().union(
                                 *(r['countermarker_overlap'] for r, _ in leaders))),
                             'rank': list(best)})
    alternatives.sort(key=lambda v: v['rank'], reverse=True)
    lead = None
    reason = 'no_eligible_candidate'
    if alternatives:
        top = alternatives[0]
        if len(alternatives) > 1 and top['rank'] == alternatives[1]['rank']:
            reason = 'tied_groups'
        elif not top['distinct_support']:
            reason = 'shared_only'
        else:
            lead, reason = top['group'], 'candidate_only'
    return {'leading_candidate': lead, 'reason': reason, 'alternatives': alternatives}
