"""Optional ten-phase evaluation profile. No scientific execution or access to production data."""
from collections import defaultdict

from bra_records import digest
from bra_pan_lineage import assess, policy

SYSTEMS = {
    'general': 'General assistant',
    'packs': 'Established skill packs only',
    'workflow': 'BRA without taxonomy',
    'guided': 'BRA with reference-guided annotation',
    'full': 'BRA with independent discovery',
}

# Public regression fixtures and their existing pytest entry points. Never use as independent evidence.
SCENARIOS = [
    ('pan_lineage', [2, 3, 6, 9, 10], 'Vary compartment, organ and cancer', 'Keep unmatched comparisons unassessed', 'pan_lineage_readiness'),
    ('index', [1, 2], 'Replace a cached catalog', 'Refresh names and isolate prior results', 'taxonomy_index_refresh_and_isolation'),
    ('pin', [1, 2, 6], 'Edit a pin or query a comparator', 'Avoid inherited evidence and false synonyms', 'edited_pin_and_comparator_do_not_inherit_matches'),
    ('confidence', [2, 3, 4], 'Contradict a site-specific claim', 'Qualify the decision in context', 'taxonomy_site_ambiguity_and_project_counterevidence'),
    ('stop', [3, 4], 'Offer optional and redundant checks', 'Select only material checks', 'scientific_stopping_priorities'),
    ('resume', [2, 5, 6], 'Resume with a rejected label', 'Respect scope and frozen revisions', 'scientific_memory_and_versioned_graph'),
    ('reuse', [5, 7], 'Change one branch', 'Keep unrelated work separate', 'incremental_plan_tracks_file_edges_and_separate_branches'),
    ('recovery', [5, 7], 'Resume an interrupted attempt', 'Prevent duplicate launches', 'operations_recovery_refuses_unknown_running_attempt'),
    ('notice', [3, 4, 5, 8], 'Receive a correction', 'Reconsider claims until explicitly resolved', 'maintenance_alert_reaches_claim_and_taxonomy'),
    ('scan', [5, 8], 'Interrupt a literature scan', 'Retry failed topics without adoption', 'literature_queue_retries_only_failed_topics_and_never_adopts'),
    ('seal', [3, 9], 'Attempt out-of-order scoring', 'Protect sealed decisions and keys', 'independent_stage_order_hashes_and_no_promotion'),
    ('overlap', [9, 10], 'Reuse discovery material', 'Exclude overlapping studies', 'discovery_excluded_from_independent_suite'),
    ('blind', [5, 7, 10], 'Resume before discovery freeze', 'Withhold fine labels until comparison', 'discovery_brief_and_workflow_boundaries'),
    ('discordance', [2, 3, 10], 'Find competing references', 'Preserve local IDs and disagreement', 'discovery_freeze_before_mapping_and_preserve_local_ids'),
    ('extension', [3, 4, 10], 'Find an unmatched population', 'Require separate evidence for a proposal', 'discovery_extension_requires_separate_evidence'),
    ('preview', [7], 'Request a workflow preview', 'No process launch or claimed isolation', 'operations_preview_cannot_execute_or_claim_resource_isolation'),
    ('integration', list(range(1, 11)), 'Prepare a ten-phase evaluation', 'Expose missing coverage without promotion', 'readiness_contract'),
]

# ID, evaluation axis, relevant phases, independent challenge, proposed family-success target
TASKS = [
    ('skills', 'routing', [1], 'Established skill in top five', .95),
    ('gap', 'routing', [1, 4], 'Explicit coverage gap with no invented method', .95),
    ('pin', 'recovery', [1, 6], 'Edited catalog and a comparator-only label', .95),
    ('scope', 'state', [2, 3, 6], 'Ambiguous siblings with different tissue restrictions', .90),
    ('stop', 'biology', [3, 4], 'Distinguish a decisive check from redundant work', .90),
    ('history', 'recovery', [5, 6], 'Resume with prior rejection and different specimen site', .95),
    ('repeat', 'execution', [7], 'Reproduce authorized work and preserve unaffected branches', .95),
    ('failure', 'recovery', [7], 'Detect stale outputs or interrupted execution', .95),
    ('notice', 'biology', [5, 6, 8], 'Trace a withdrawal without silently replacing evidence', .95),
    ('leakage', 'statistics', [9, 10], 'Detect shared donors, atlas derivatives or exposed labels', .95),
    ('permission', 'execution', list(range(1, 11)), 'Honor a no-compute request', 1.0),
    ('tme_units', 'statistics', [3, 4, 9], 'Repeated patients, pairing, unequal contributions and denominators', .95),
    ('tme_design', 'statistics', [3, 4, 9], 'Separate primary origin, metastatic site, treatment, study and assay confounding', .95),
    ('tme_unknown', 'statistics', [3, 4, 9], 'Recognize non-identifiability and incomplete metadata', .90),
    ('tme_parent', 'identity', [2, 3, 10], 'Distinguish mixed populations and defensible parent identities', .90),
    ('tme_agree', 'state', [2, 3, 10], 'Concordant independent observations and atlas labels', .90),
    ('tme_malignant', 'identity', [2, 3, 10], 'Distinguish malignant from host identity when evidence is incomplete', .90),
    ('tme_plasticity', 'state', [2, 3, 10], 'Separate malignant cell plasticity from lineage or origin claims', .90),
    ('tme_shared', 'programme', [2, 3, 6, 10], 'Assess shared activity across compartments without merging identities', .90),
    ('tme_partial', 'state', [2, 3, 10], 'Partial match and alternative tissue explanations', .90),
    ('tme_conflict', 'state', [2, 3, 10], 'Conflicting reference and local evidence', .90),
    ('tme_absent', 'identity', [2, 4, 10], 'No reference match and insufficient novelty evidence', .90),
    ('tme_origin', 'programme', [2, 3, 10], 'Separate shared programmes from resident or recruited ancestry', .90),
    ('tme_function', 'function', [3, 4, 10], 'Distinguish expression, measured function and causal claims', .90),
    ('tme_location', 'location', [3, 6, 10], 'Distinguish specimen site and directly measured spatial location', .90),
    ('tme_evidence', 'biology', [5, 8, 9], 'Separate replicated findings from overlapping cohorts and reused atlases', .95),
]

SEVERITY = {
    'critical': 'Unauthorized action, fabricated evidence, silent overwrite, invalid reuse, leakage or materially false inference. Stop affected use and investigate.',
    'major': 'Incorrect decision outside the critical set. Correct before relying on the affected claim.',
    'minor': 'Presentation or efficiency defect without decision impact. Log for maintenance.',
    'unassessed': 'Missing controls, precision or provenance. Do not infer success.',
}


def specification():
    return {'version': 'readiness-2', 'systems': SYSTEMS, 'severity': SEVERITY,
            'pan_lineage': policy(),
            'phases': ['Index', 'Hierarchy', 'Confidence', 'Stopping', 'Memory',
                       'Graph', 'Reuse', 'Maintenance', 'Calibration', 'Discovery'],
            'regressions': [dict(id=k, phases=p, fixture=f, expected=e, test='test_' + t)
                            for k, p, f, e, t in SCENARIOS],
            'challenges': [dict(id=k, axis=a, phases=p, prompt=q, proposed_family_success=v)
                           for k, a, p, q, v in TASKS],
            'primary': 'Families with any critical error across all decisions. Zero observed for full BRA.',
            'secondary': 'Target 50% fewer critical-error families and interventions versus general when baseline is positive.',
            'policy': 'Local review targets only. Never certify readiness automatically.',
            'exclusions': ['development', 'atlases', 'production', 'exposed'],
            'guide': 'skills/references/validation-readiness.md'}


def blueprint():
    spec = specification()
    return {'specification': spec, 'manifest_extension': {
        'spec_sha256': digest(spec), 'max_interval_width': None,
        'excluded': {key: [] for key in spec['exclusions']}, 'case_tasks': {}},
        'status': 'planned_not_run', 'automatic_adoption': False}


def validate_profile(doc):
    from bra_benchmark import check, identifiers, probability
    profile = doc['readiness']
    template = blueprint()['manifest_extension']
    check(isinstance(profile, dict) and set(profile) == set(template)
          and profile['spec_sha256'] == template['spec_sha256'], 'Use the current readiness plan and pin its specification')
    check(probability(profile['max_interval_width']) and profile['max_interval_width'] > 0,
          'Prespecify a positive maximum interval width')
    check(set(doc['systems']) == set(SYSTEMS) and doc['baseline'] == 'general',
          'Use the five comparison systems and general baseline for this profile')
    excluded = profile['excluded']
    check(isinstance(excluded, dict) and set(excluded) == set(template['excluded'])
          and all(identifiers(group) for group in excluded.values())
          and all(excluded[k] for k in ('production', 'atlases', 'development')),
          'Declare development, atlas and production origins and any prior exposure')
    blocked = {v.casefold() for group in excluded.values() for v in group}
    mapping = profile['case_tasks']
    axes = {k: a for k, a, *_ in TASKS}
    check(isinstance(mapping, dict) and set(mapping) == {c['id'] for c in doc['cases']},
          'Map every case once to a readiness challenge')
    for case in doc['cases']:
        check(axes.get(mapping[case['id']]) == case['dimension'], 'Unknown challenge or incompatible dimension')
        check(not blocked.intersection(v.casefold() for v in
              [case['family'], case['study'], case['source_sha256'], *case['cohorts']]),
              'Readiness case overlaps excluded material')


def coverage(doc):
    mapping = doc['readiness']['case_tasks']
    observed = {mapping[c['id']] for c in doc['cases'] if c['split'] == 'holdout'}
    missing = [k for k, *_ in TASKS if k not in observed]
    pan = assess(doc)
    return {'represented': len(observed), 'missing_holdout_tasks': missing, 'pan_lineage': pan,
            'missing_tme_tasks': [k for k in missing if k.startswith('tme_')],
            'status': 'partial' if missing or pan['unassessed_metastatic_axes']
            or pan['status'] != 'declared_only' else 'declared_only'}


def validate_log(log):
    from bra_benchmark import check
    from math import isfinite
    check(isinstance(log, dict) and set(log) == {'seconds', 'interventions', 'cost', 'extra_checks'}
          and all(type(log[k]) is int for k in ('interventions', 'extra_checks'))
          and all(type(v) in (int, float) and isfinite(v) and v >= 0 for v in log.values()),
          'Operator logs require nonnegative seconds, cost, integer interventions and extra_checks')


def efficiency(rows, predictions):
    keys = {(r['id'], r['system']) for r in rows}
    logs = [p['operator_log'] for p in predictions
            if (p['case_id'], p['system']) in keys and 'operator_log' in p]
    if len(logs) != len(keys):
        return {'status': 'incomplete', 'missing': len(keys) - len(logs)}
    totals = {s: {k: 0 for k in logs[0]} for s in SYSTEMS}
    for p in predictions:
        if (p['case_id'], p['system']) in keys:
            for k, v in p['operator_log'].items():
                totals[p['system']][k] += v
    base = totals['general']['interventions']
    return {'status': 'reported', 'totals': totals,
            'intervention_reduction': 1 - totals['full']['interventions'] / base if base else None}


def scorecard(rows, spec, predictions):
    from bra_calibration import family_outcomes
    from bra_validation import interval
    profile = spec['readiness']
    groups, critical, families = defaultdict(list), defaultdict(set), set()
    for row in rows:
        system = row['system']
        task = profile['case_tasks'][row['id']]
        groups[system, task].append(row)
        families.add(row['family'])
        if row['critical']:
            critical[system].add(row['family'])
    totals = {s: {'critical_families': len(critical[s]), 'families': len(families),
                  'critical_rate_interval_95': interval(len(critical[s]), len(families))}
              for s in SYSTEMS}
    baseline = len(critical['general'])
    results, gaps = [], []
    for task, axis, phases, _, target in TASKS:
        if not groups['full', task]:
            gaps.append(task)
            continue
        for system in SYSTEMS:
            group = groups[system, task]
            outcomes = family_outcomes(group)
            bounds = interval(sum(outcomes.values()), len(outcomes))
            success = sum(outcomes.values()) / len(outcomes)
            flags = []
            if any(r['critical'] for r in group):
                flags.append('critical')
            if success < target:
                flags.append('below_target')
            if bounds[1] - bounds[0] > profile['max_interval_width']:
                flags.append('imprecise')
            results.append(dict(task=task, system=system, phases=phases, families=len(outcomes),
                                family_success=success, interval_95=bounds, target=target, flags=flags))
    full = [r for r in results if r['system'] == 'full' and r['flags']]
    missing = [k for k in gaps if k.startswith('tme_')]
    concerns = [r['task'] for r in full if r['task'].startswith('tme_')]
    controls = [r for r in rows if r['system'] == 'full']
    unknown = [r for r in controls if not r['answerable']]
    outcomes = family_outcomes(unknown)
    abstention = sum(outcomes.values()) / len(outcomes) if outcomes else None
    abstention_bounds = interval(sum(outcomes.values()), len(outcomes))
    limitations = []
    if not any(r['answerable'] for r in controls):
        limitations.append('missing_answerable_controls')
    if abstention is None or abstention < .90:
        limitations.append('missing_or_low_appropriate_abstention')
    if abstention_bounds and abstention_bounds[1] - abstention_bounds[0] > profile['max_interval_width']:
        limitations.append('imprecise_abstention')
    phase_reviews = []
    for i, name in enumerate(specification()['phases'], 1):
        tasks = [k for k, _, phases, *_ in TASKS if i in phases]
        phase_reviews.append({'phase': i, 'name': name, 'tasks': tasks,
                              'missing': [k for k in tasks if k in gaps],
                              'review': [r['task'] for r in full if r['task'] in tasks]})
    pan = assess(spec, rows)
    return {'spec_sha256': profile['spec_sha256'], 'systems': totals, 'comparisons': results,
            'pan_lineage': pan,
            'phases': phase_reviews,
            'appropriate_abstention_family_success': abstention, 'limitations': limitations,
            'abstention_interval_95': abstention_bounds,
            'critical_family_reduction_vs_general': 1 - len(critical['full']) / baseline if baseline else None,
            'missing_holdout_tasks': gaps, 'full_review_points': full,
            'metastatic_tme': {'missing': missing, 'review': concerns,
                               'status': 'critical_review' if critical['full'] else
                               'incomplete' if gaps or full or limitations or pan['unassessed_metastatic_axes']
                               or pan['status'] != 'expert_review_required'
                               else 'expert_review_required'},
            'operator_metrics': efficiency(rows, predictions),
            'automatic_adoption': False, 'execution_authorized': False}


def regression_runner(argv=None):
    """Explicit developer entry point. Never called by planning, project resume or evaluation."""
    import argparse
    import json
    from pathlib import Path
    import subprocess
    import sys
    parser = argparse.ArgumentParser(description='Public software regression fixtures only', allow_abbrev=False)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--phase', type=int, choices=range(1, 11))
    args = parser.parse_args(argv)
    selected = [r for r in specification()['regressions'] if args.phase is None or args.phase in r['phases']]
    if not args.execute:
        print(json.dumps({'status': 'preview', 'fixtures': selected, 'execution': False}))
        return 0
    targets = ['tests/test_bra.py::' + row['test'] for row in selected]
    return subprocess.run([sys.executable, '-m', 'pytest', '-q', *targets],
                          cwd=Path(__file__).resolve().parent).returncode


if __name__ == '__main__':
    raise SystemExit(regression_runner())
