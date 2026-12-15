"""Structured biological evidence and claim review; no text is promoted into a verified result."""
from bra_records import archive_then_save, load, locked, project

CEILINGS = ('putative state', 'association', 'mechanism needs experiment', 'validated in independent cohort')
EVIDENCE_TYPES = ('experimental', 'observational', 'computational', 'review', 'method_documentation', 'unknown')


def merge(root, patch):
    root = project(root)
    from bra_memory import remember
    if not isinstance(patch, dict) or set(patch) - {'sources', 'claims', 'memory'}:
        raise ValueError('Evidence updates contain sources, claims or scientific memory')
    with locked(root, 'evidence'):
        data = load(root / 'bra/evidence.json', {'schema': 1, 'sources': [], 'claims': []})
        remember(data, patch.get('memory', []))
        for section in ('sources', 'claims'):
            updates = patch.get(section, [])
            if not isinstance(updates, list):
                raise ValueError(f'{section} must be a list')
            existing = {r['id']: r for r in data[section]}
            ids = set()
            for item in updates:
                if not isinstance(item, dict) or not isinstance(item.get('id'), str) or not item['id'].strip():
                    raise ValueError('Every evidence item needs a stable nonempty id')
                if item['id'] in ids:
                    raise ValueError('Duplicate ID in one update')
                ids.add(item['id'])
                record = dict(existing.get(item['id'], {}), **item)
                if section == 'sources':
                    if not record.get('citation') or record.get('evidence_type', 'unknown') not in EVIDENCE_TYPES:
                        raise ValueError('A source needs a citation and a recognized evidence_type')
                    record.setdefault('evidence_type', 'unknown')
                    record.setdefault('cohort_ids', [])
                    if not isinstance(record['cohort_ids'], list) or any(not isinstance(x, str) for x in record['cohort_ids']):
                        raise ValueError('cohort_ids must be a list of study-qualified cohort identifiers')
                    record.setdefault('verification', 'not_independently_verified')
                    if not isinstance(record.get('context', {}), dict):
                        raise ValueError('Source context must be an object containing biological context fields')
                else:
                    if not record.get('observation') or record.get('ceiling', 'association') not in CEILINGS:
                        raise ValueError('A claim needs an observation and a recognized claim ceiling')
                    record.setdefault('ceiling', 'association')
                    for field in ('support', 'contradictions', 'result_ids', 'alternatives'):
                        record.setdefault(field, [])
                        if not isinstance(record[field], list) or any(not isinstance(x, str) for x in record[field]):
                            raise ValueError(f'{field} must be a list of strings')
                    record.setdefault('status', 'proposed')
                    if not isinstance(record.get('uncertainties', []), list):
                        raise ValueError('Claim uncertainties must be a list')
                existing[item['id']] = record
            data[section] = list(existing.values())
        known = {s['id'] for s in data['sources']}
        for claim in data['claims']:
            unknown = set(claim['support'] + claim['contradictions']) - known
            if unknown:
                raise ValueError(f"Claim {claim['id']} references unknown sources: {sorted(unknown)}")
        archive_then_save(root, 'bra/evidence.json', data)
    return review(root)


def review(root):
    from bra_maintenance import affected_sources
    root = project(root)
    data = load(root / 'bra/evidence.json', {'schema': 1, 'sources': [], 'claims': []})
    sources = {s['id']: s for s in data['sources']}
    registry = load(root / 'Reports/OMICS_RESULTS_REGISTRY.json').get('results', {})
    intake = load(root / 'bra/intake.json')
    project_context = {
        'species': sorted({str(d['organism']) for d in intake.get('datasets', []) if d.get('organism')}),
        'tissue': sorted({str(s['tissue']) for s in intake.get('samples', []) if s.get('tissue')})}
    findings = []
    alerts = affected_sources(root, data)
    for claim in data['claims']:
        gaps = []
        changed = alerts.intersection(claim.get('support', []) + claim.get('contradictions', []))
        if changed:
            gaps.append({'field': 'source_alert', 'sources': sorted(changed),
                         'importance': 'Review the affected evidence before reusing this interpretation.'})
        for field in ('interpretation', 'alternatives', 'discriminating_check', 'decision'):
            if not claim.get(field):
                gaps.append({'field': field, 'importance': 'clarify only if it changes the intended claim'})
        missing_results = [key for key in claim.get('result_ids', []) if key not in registry]
        if not claim.get('result_ids'):
            gaps.append({'field': 'result_ids', 'importance': 'A project finding needs executed, registered evidence; literature alone cannot supply it'})
        if missing_results:
            gaps.append({'field': 'result_ids', 'missing': missing_results, 'importance': 'No execution evidence for these keys'})
        linked = [sources[s] for s in claim.get('support', []) if s in sources]
        applicability = []
        for source in linked:
            scope = source.get('context', {})
            for field, values in project_context.items():
                declared = scope.get(field)
                if not declared or not values:
                    label = 'unknown'
                elif str(declared).casefold() in {v.casefold() for v in values}:
                    label = 'declared_match'
                else:
                    label = 'different_or_unresolved_terminology'
                applicability.append({'source': source['id'], 'field': field, 'status': label,
                                      'reason': 'Different biological context requires interpretation; it is not automatically excluded.'})
        cohorts = {}
        for source in linked:
            for cohort in source.get('cohort_ids', []):
                cohorts.setdefault(cohort, []).append(source['id'])
        overlap = {key: ids for key, ids in cohorts.items() if len(ids) > 1}
        if overlap:
            gaps.append({'field': 'independence', 'overlap': overlap, 'importance': 'Shared cohort evidence is not independent replication'})
        if claim.get('ceiling') == 'validated in independent cohort':
            gaps.append({'field': 'independence', 'importance': 'Independent replication requires substantive review of cohort overlap, selection and results; source count is insufficient'})
        if claim.get('contradictions'):
            gaps.append({'field': 'contradictions', 'importance': 'Explain conflicting evidence before retaining the interpretation'})
        findings.append({'id': claim['id'], 'observation': claim['observation'], 'interpretation': claim.get('interpretation'),
                         'ceiling': claim.get('ceiling'), 'review_points': gaps,
                         'support': linked, 'contradictions': [sources[s] for s in claim.get('contradictions', []) if s in sources],
                         'context_applicability': applicability,
                         'status': 'requires_scientific_review', 'confidence': 'unknown'})
    return {'schema': 1, 'claims': findings, 'sources': data['sources'],
            'automatic_claim_promotion': False,
            'limit': 'Checks evidence structure and declared cohort overlap, not factual truth, mechanistic causality or complete independence.'}


def queries(root):
    """Prepare explicit literature questions. Nothing is transmitted to an external service."""
    root = project(root)
    evidence = load(root / 'bra/evidence.json', {'claims': []})
    return {'execution': False, 'queries': [
        {'claim': c['id'], 'terms': c.get('search_terms', []),
         'questions': ['What direct evidence supports this interpretation in the relevant biological context?',
                       'What conflicting findings, corrections or alternative mechanisms exist?',
                       'Which experiment or observation distinguishes the recorded alternatives?'],
         'source_priorities': ['primary experimental studies', 'independent cohorts', 'curated annotations with evidence codes'],
         'privacy': 'Use public biological terms only; do not send patient identifiers or unpublished private findings to external search.'}
        for c in evidence['claims']],
        'action': 'The agent retrieves sources through available literature tools when authorized and records context, evidence type and contradictions.'}
