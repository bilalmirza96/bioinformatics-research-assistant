"""Descriptive review of held-out decisions. Never infer cell labels from a stratum."""
from collections import defaultdict
from itertools import combinations

COMPARTMENTS = {
    'MYL': 'Myeloid', 'DEN': 'Dendritic', 'TCL': 'T cell', 'NKC': 'NK cell',
    'BPL': 'B and plasma', 'MST': 'Mast', 'FIB': 'Fibroblast', 'END': 'Endothelial',
    'MUR': 'Mural', 'HOS': 'Host parenchyma', 'MAL': 'Malignant', 'OTH': 'Other or unresolved',
}
ALIASES = {name.casefold(): code for code, name in COMPARTMENTS.items()}
ALIASES.update({code.casefold(): code for code in COMPARTMENTS})
ALIASES.update({'malignant cells': 'MAL', 'tumor cells': 'MAL', 'tumour cells': 'MAL',
                'unresolved': 'OTH', 'other': 'OTH', 't cells': 'TCL', 'nk cells': 'NKC',
                'fibroblasts': 'FIB', 'dendritic cells': 'DEN', 'mast cells': 'MST',
                'endothelial cells': 'END', 'mural cells': 'MUR', 'host parenchymal cells': 'HOS'})
AXES = ('lineage', 'organ', 'cancer')
DIMENSIONS = ('identity', 'state', 'programme')
STRATA = ('lineage', 'tissue', 'primary_cancer', 'setting', 'contrast')
MISSING = {'', 'na', 'n/a', 'unknown', 'unspecified', 'missing', 'mixed', 'none', 'null'}
TARGET = .90


def policy():
    return {'compartments': COMPARTMENTS, 'aliases': ALIASES, 'dimensions': DIMENSIONS,
            'axes': AXES, 'case_fields': STRATA, 'settings': ['primary', 'metastatic'],
            'proposed_family_success': TARGET,
            'comparison': 'Hold task, setting and the two other axes fixed. Use contrast to partition distinct questions.',
            'limits': 'Descriptive held-out comparisons only. Unrepresented groups are unassessed.'}


def normalize(value):
    key = ' '.join(value.casefold().split())
    return '' if key in MISSING else key


def design(spec):
    tasks = spec['readiness']['case_tasks']
    within, matched, incomplete = defaultdict(list), defaultdict(lambda: defaultdict(list)), []
    for case in spec['cases']:
        if case['split'] != 'holdout' or case['dimension'] not in DIMENSIONS:
            continue
        key = case['id']
        lineage = ALIASES.get(normalize(case.get('lineage', '')))
        values = dict(lineage=lineage, organ=normalize(case.get('tissue', '')),
                      cancer=normalize(case.get('primary_cancer', '')))
        setting = normalize(case.get('setting', ''))
        if tasks[key] in ('tme_malignant', 'tme_plasticity') and lineage != 'MAL':
            incomplete.append({'id': key, 'missing_or_unrecognized': ['malignant_target']})
            continue
        if lineage:
            within[lineage, case['dimension']].append(case)
        absent = [axis for axis in AXES if not values[axis]]
        if setting not in ('primary', 'metastatic'):
            absent.append('setting')
        if absent:
            incomplete.append({'id': key, 'missing_or_unrecognized': absent})
            continue
        for axis in AXES:
            fixed = tuple((k, values[k]) for k in AXES if k != axis)
            group = (axis, tasks[key], setting, normalize(case.get('contrast', '')), fixed)
            matched[group][values[axis]].append(case)
    return within, matched, incomplete


def assess(spec, rows=None):
    from bra_calibration import family_outcomes
    from bra_validation import interval
    within, matched, incomplete = design(spec)
    indexed = {(r['system'], r['id']): r for r in rows or []}
    width = spec['readiness']['max_interval_width']
    flagged = set()

    def describe(cases):
        families = {c['family'] for c in cases}
        item = {'cases': len(cases), 'families': len(families),
                'status': 'unassessed' if not cases else 'declared' if rows is None else 'assessed'}
        if not cases or rows is None:
            return item
        scores = {}
        for system in spec['systems']:
            group = [indexed[system, c['id']] for c in cases]
            outcomes = family_outcomes(group)
            successes = sum(outcomes.values())
            bounds = interval(successes, len(outcomes))
            rate = successes / len(outcomes)
            critical = {r['family'] for r in group if r['critical']}
            flags = []
            if critical:
                flags.append('critical')
            if bounds[1] - bounds[0] > width:
                flags.append('imprecise')
            if rate < TARGET:
                flags.append('below_target')
            if system == 'full' and flags:
                flagged.update(c['id'] for c in cases)
            scores[system] = {'family_success': rate, 'interval_95': bounds,
                              'critical_families': len(critical), 'flags': flags}
        item['systems'] = scores
        return item

    matrix = {code: {dim: describe(within[code, dim]) for dim in DIMENSIONS}
              for code in COMPARTMENTS}
    missing = [code for code, cells in matrix.items() if not any(v['cases'] for v in cells.values())]
    comparisons = {axis: [] for axis in AXES}
    for (axis, task, setting, contrast, fixed), levels in sorted(matched.items()):
        if len(levels) < 2:
            continue
        sides = {level: describe(cases) for level, cases in sorted(levels.items())}
        pairs = []
        for a, b in combinations(sides, 2):
            common = {c['family'] for c in levels[a]} & {c['family'] for c in levels[b]}
            pair = {'levels': [a, b], 'shared_families': len(common)}
            if rows is not None:
                pair['success_difference_first_minus_second'] = {
                    s: sides[a]['systems'][s]['family_success'] - sides[b]['systems'][s]['family_success']
                    for s in spec['systems']}
            pairs.append(pair)
        comparisons[axis].append({'task': task, 'setting': setting, 'contrast': contrast,
                                  'fixed': dict(fixed), 'levels': sides, 'pairs': pairs})
    absent_axes = [k for k, v in comparisons.items() if not v]
    metastatic_gaps = [k for k, v in comparisons.items() if not any(c['setting'] == 'metastatic' for c in v)]
    metastatic = {code: [] for code in COMPARTMENTS}
    for axis, groups in comparisons.items():
        covered = set()
        for group in groups:
            if group['setting'] == 'metastatic':
                covered.update(group['levels'] if axis == 'lineage' else [group['fixed']['lineage']])
        for code in metastatic:
            if code not in covered:
                metastatic[code].append(axis)
    return {'within_lineage': matrix, 'unassessed_compartments': missing,
            'unassessed_metastatic_axes_by_compartment': metastatic,
            'cross_comparisons': comparisons, 'unassessed_axes': absent_axes,
            'unassessed_metastatic_axes': metastatic_gaps,
            'incomplete_context': incomplete, 'full_review_case_ids': sorted(flagged),
            'status': 'unassessed' if missing or absent_axes else 'review' if flagged or incomplete else
                      'declared_only' if rows is None else 'expert_review_required',
            'limit': 'Matched metadata does not prove biological equivalence, independence or causal effects.'}
