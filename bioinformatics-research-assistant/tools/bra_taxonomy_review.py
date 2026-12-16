"""Advisory taxonomy reasoning over reference metadata. No expression or sample scoring."""
import json
from pathlib import Path

from bra_taxonomy_index import canonical

ORGANS = {'lung': 'lng', 'liver': 'liv', 'brain': 'bra', 'bone': 'bon', 'colon': 'col',
          'skin': 'skn', 'ovary': 'ova', 'adrenal': 'adr', 'peritoneum': 'per',
          'pleura': 'plu', 'spinal cord': 'spc', 'central nervous system': 'cns'}
SPP1 = 'MYL.MDM.hypoxic_angiogenic~spp1_hi'
LINKS = {
    SPP1: ['MYL.MDM.lipid_handling', 'MYL.MDM.complement_phagocytic',
           'MYL.MDM.ifn2_chemokine_polarized~cxcl9_hi', 'MYL.OCL.bone_resorbing@bon'],
    'MYL.MDM.complement_phagocytic': ['MYL.RTM.perivascular_interstitial', SPP1],
    'MYL.RTM.perivascular_interstitial': ['MYL.MDM.complement_phagocytic'],
    'MYL.MDM.lipid_handling': [SPP1, 'MYL.RTM.alveolar_surfactant@lng'],
    'MYL.OCL.bone_resorbing@bon': [SPP1],
}


def context_tissue(root):
    # Reuse only a single, unambiguous declared specimen site. Never infer it from tumour origin.
    folder = Path(root) / 'bra'
    try:
        intake = folder / 'intake.json'
        rows = json.loads(intake.read_text(encoding='utf8')).get('samples', []) if intake.exists() else []
        values = [canonical(row.get('tissue')) for row in rows]
        saved = folder / 'experiment.json'
        if saved.exists():
            observation = json.loads(saved.read_text(encoding='utf8')).get('observations', {}).get('tissue', {})
            if observation.get('status') in ('observed', 'declared'):
                values.append(canonical(observation.get('value')))
        sites = {ORGANS.get(v, v) for v in values}
        if len(sites) == 1:
            return sites.pop()
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return ''


def scope(key, site, catalog):
    organ = key.partition('@')[2].split('~')[0]
    if not organ:
        return 'unrestricted'
    if not site:
        return 'unknown'
    groups = catalog.get('organ_groups', {})
    if site == organ or site in groups.get(organ, []):
        return 'matched'
    if organ in groups.get(site, []) or site not in set(ORGANS.values()) | set(groups) | {
            v for values in groups.values() for v in values}:
        return 'unknown'
    return 'other_site'


def panel(state):
    tiers = state.get('marker_evidence', {})
    held = {g for t in ('C', 'D', 'X') for g in tiers.get(t, [])}
    return [g for g in state.get('specific_genes', []) if g not in held]


def differential(key, site, indexed):
    catalog, _, states, families, lineages = indexed
    lineage, state = states[key]
    identity = state.get('identity')
    targets = panel(state)
    peers = families.get(identity, [])
    siblings = [member for group in catalog.get('sibling_groups', {}).values()
                if identity in group.get('members', []) for member in group['members'] if member != identity]
    candidates = {}
    def consider(other, reason):
        if other == key or other not in states or other in candidates:
            return
        context = scope(other, site, catalog)
        alt = states[other][1]
        if context == 'other_site' or alt.get('assign') == 'overlay':
            return
        candidates[other] = (reason, context)

    for other in LINKS.get(key, []):
        consider(other, 'curated contrast')
    for other in peers:
        consider(other, 'same identity')
    for sibling in siblings:
        for other in families.get(sibling, []):
            consider(other, 'sibling identity')
    for other in lineages[lineage]:
        alt = states[other][1]
        if state.get('programme') and alt.get('programme') == state['programme']:
            consider(other, 'shared programme')
        elif set(targets).intersection(panel(alt)):
            consider(other, 'shared panel genes')
    def priority(other):
        reason, context = candidates[other]
        return (reason != 'curated contrast', context == 'unknown', reason != 'same identity',
                -len(set(targets).intersection(panel(states[other][1]))))
    alternatives = []
    for other in sorted(candidates, key=priority)[:4]:
        alt = states[other][1]
        reason, context = candidates[other]
        other_panel = panel(alt)
        alternatives.append({'id': other, 'label': alt.get('label'), 'reason': reason, 'site': context,
                             'target_panel_only': [g for g in targets if g not in other_panel][:4],
                             'alternative_panel_only': [g for g in other_panel if g not in targets][:4]})
    return alternatives


def advise(hit, indexed, tissue):
    catalog = indexed[0]
    state, key, evidence = hit['record'], hit['id'], hit['evidence']
    identity = state.get('identity')
    parent = catalog.get('identity', {}).get(identity, {})
    site = ORGANS.get(canonical(tissue), canonical(tissue))
    fit = scope(key, site, catalog)
    overlay = state.get('assign') == 'overlay'
    ranks = evidence.get('marker_evidence', {})
    blocked = ranks.get('X', []) + ranks.get('D', [])
    note = evidence.get('note', '').partition('**Interpretation and nearest alternative**')[2]
    differential_note = note.partition('**Source review**')[0].strip()
    hit['hierarchy'] = {'lineage': hit['lineage'], 'identity': identity,
                        'parent_name': parent.get('display_name'), 'parent_ontology': parent.get('cl_id'),
                        'state': None if overlay else key, 'overlay': key if overlay else None,
                        'programme': state.get('programme'), 'site_fit': fit}
    hit['differential'] = {
        'interpretation': differential_note, 'alternatives': differential(key, site, indexed),
        'source_comparators': state.get('comparators', []),
        'limits': 'Panel differences suggest questions only. Mixed populations and technical artifacts remain possible.'}
    hit['confidence'] = {
        'literature': {'status': 'review_gap' if evidence.get('gap') else 'curated_reference',
                       'anchor': state.get('type_specimen'), 'source_gaps': evidence.get('source_gaps', [])},
        'markers': {'tiers': ranks, 'withheld': blocked, 'unlisted': 'unreviewed',
                    'countermarker_conflicts': state.get('countermarker_conflicts', [])},
        'assignment': 'unassessed', 'reproducibility': 'unassessed',
        'biology': {'identity': 'reference_only', 'state': 'reference_only',
                    'location': 'unassessed', 'function': 'unassessed'}}

def attach_reviews(result, root):
    """Keep project claims separate. Neither a registry link nor a citation proves replication."""
    if not result['matches']:
        return
    file = Path(root) / 'bra/evidence.json'
    if not file.is_file():
        return
    try:
        data = json.loads(file.read_text(encoding='utf8'))
        from bra_maintenance import affected_sources
        alerts = affected_sources(Path(root), data)
        claims = data.get('claims', [])
        decisions = {m['id']: m for m in data.get('memory', [])}
        by_id = {}
        for claim in claims:
            if not claim.get('taxonomy_id') or claim.get('taxonomy_version') != result['version']:
                continue
            if claim.get('tissue'):
                a, b = canonical(claim['tissue']), canonical(result.get('tissue'))
                if ORGANS.get(a, a) != ORGANS.get(b, b):
                    continue
            dimensions = claim.get('confidence', {})
            recorded = {k: dimensions[k] for k in ('assignment', 'reproducibility', 'biology')
                        if k in dimensions and claim.get('result_ids')}
            by_id.setdefault(claim['taxonomy_id'], []).append({
                'source_alerts': sorted(alerts.intersection(claim.get('support', []) + claim.get('contradictions', []))),
                'claim': claim['id'], 'recorded_only': recorded, 'results': claim.get('result_ids', []),
                'contradictions': claim.get('contradictions', []), 'ceiling': claim.get('ceiling'),
                'tissue': claim.get('tissue')})
        for hit in result['matches']:
            if hit['id'] in by_id:
                hit['confidence']['project_reviews'] = by_id[hit['id']]
            matched = []
            for record in decisions.values():
                if record.get('taxonomy_id') != hit['id'] or record.get('taxonomy_version') != result['version']:
                    continue
                a, b = canonical(record.get('tissue')), canonical(result.get('tissue'))
                if a and ORGANS.get(a, a) != ORGANS.get(b, b):
                    continue
                matched.append({k: record[k] for k in ('id', 'text', 'source', 'status', 'frozen', 'tissue', 'kind')
                                if k in record})
                matched[-1]['source_alerts'] = sorted(alerts.intersection(
                    [record['source']] + record.get('support', []) + record.get('contradictions', [])))
            if matched:
                hit['project_memory'] = matched
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        result['project_review_gap'] = 'Project evidence could not be read. Showing reference guidance only.'


def stopping(result):
    hits = result['matches']
    eligible = [h for h in hits if h['hierarchy']['site_fit'] != 'other_site']
    identities = {h['hierarchy']['identity'] for h in eligible}
    parent = next(iter(identities)) if len(identities) == 1 else None
    if not hits:
        action, reason = 'preserve_source', result.get('gap')
    elif not eligible:
        action, reason = 'preserve_source', 'The named reference is restricted to another site.'
    elif parent and canonical(result.get('query')) == canonical(parent) and len(eligible) > 1:
        action = 'stop_at_parent'
        reason = 'The query names the parent. Retain child-specific disagreements and alerts with their respective states.'
    elif any(m.get('status') == 'rejected' for h in eligible for m in h.get('project_memory', [])):
        action, reason = 'preserve_source', 'A prior rejection is recorded. Check its tissue and rationale before reuse.'
    elif any(review['contradictions'] for h in eligible
             for review in h['confidence'].get('project_reviews', [])):
        action, reason = 'qualify_claim', 'A linked project claim has counterevidence. Keep the disagreement visible.'
    elif any(row.get('source_alerts') for h in eligible
             for row in h.get('project_memory', []) + h['confidence'].get('project_reviews', [])):
        action, reason = 'qualify_claim', 'A linked project source has an open alert. Review it before reuse.'
    elif result['status'] == 'record_found':
        action, reason = 'stop_at_record', 'The ID resolves the reference question only.'
    elif len(eligible) > 1:
        action = 'stop_at_parent' if parent else 'preserve_ambiguity'
        reason = 'Multiple candidates remain. Keep the common parent if it answers the question.'
    else:
        action, reason = 'retain_candidate', 'Name or tissue overlap alone cannot establish equivalence.'
    if eligible and all(h['evidence'].get('gap') for h in eligible):
        reason = 'Reference notes are incomplete. Preserve the source wording.'
        action = 'preserve_source'
    return {'action': action, 'reason': reason, 'common_identity': parent,
            'withheld_evidence': {h['id']: h['confidence']['markers']['withheld'] for h in eligible
                                  if h['confidence']['markers']['withheld']},
            'priority': 'standard_reference_review', 'execution': False,
            'next_if_material': 'Check the closest alternative in the cited population only if finer naming changes the conclusion.',
            'skip': 'No extra scoring, literature refresh or validation for a resolved naming question.'}


def check_priority(item):
    """Classify a proposed check without changing BRA gates or authorizing work."""
    if item.get('resolved') is True or item.get('redundant') is True:
        return 'unnecessary', False
    impact = item.get('decision_changed')
    material = bool(impact.strip()) if isinstance(impact, str) else impact is True
    source = item.get('basis_source')
    cited = isinstance(source, str) and bool(source.strip())
    tier = item.get('priority')
    if tier == 'unnecessary':
        return 'unnecessary', False
    if tier in ('essential', 'standard') and cited:
        return tier, True
    if not material:
        return 'unnecessary', False
    if tier == 'beyond_standard':
        return tier, False
    return 'recommended', True
