"""Create evaluation specifications and summarize supplied judgments; never execute a benchmark."""
import math

from bra_records import archive_then_save, digest, load, project

DIMENSIONS = ('routing', 'execution', 'statistics', 'biology', 'recovery')


def plan(root, save_plan=False):
    root = project(root)
    from bra_benchmark import AXES, PROTOCOL, PUBLIC_CASE_FIELDS, STAGES
    from bra_readiness import blueprint
    result = {'schema': 1, 'status': 'planned_not_run',
              'readiness': blueprint(),
              'independent_evaluation': {'protocol': PROTOCOL, 'stages': list(STAGES),
                  'dimensions': list(AXES), 'guide': 'skills/references/independent-validation.md',
                  'splits': ['calibration', 'holdout'], 'case_unit': 'independent family',
                  'calibration': 'family-weighted isotonic regression per system and dimension',
                  'metrics': ['paired wins/losses', 'critical errors', 'coverage', 'abstention',
                              'Brier score', 'fixed-bin ECE', 'risk versus coverage'],
                  'automatic_adoption': False},
              'dimensions': list(DIMENSIONS), 'case_families': [],
              'required_case_fields': list(PUBLIC_CASE_FIELDS),
              'private_keys': 'Keep answers and reviewer judgments outside public cases. Commit separate calibration and holdout hashes.',
              'judgment_fields_scope': 'Legacy summarize only. Never include in the independent manifest.',
              'judgment_fields': ['case_id', 'family', 'dimension', 'pass', 'critical_error', 'answerable', 'appropriate_abstention', 'reviewer', 'host', 'model', 'version'],
              'design': 'Independent curator holds expected answers outside agent-visible context. Include answerable controls, malformed inputs and supported abstentions. Freeze scope and criteria before evaluation.',
              'metrics': ['family-level success', 'critical errors', 'answerable coverage', 'appropriate abstention', 'human interventions', 'time to trustworthy result', 'rerun agreement'],
              'promotion': 'No automatic promotion to unattended reliability from these summaries. Judge the specific workflow, host, version and risk.',
              'execution': False}
    if save_plan:
        archive_then_save(root, 'bra/validation-plan.json', result)
    return result


def interval(successes, total):
    if not total:
        return None
    # Wilson interval for independent families; not an assertion that supplied families are independent.
    z = 1.959963984540054
    p = successes / total
    denominator = 1 + z * z / total
    middle = (p + z * z / (2 * total)) / denominator
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return [max(0, middle - half), min(1, middle + half)]


def summarize(document):
    if not isinstance(document, dict) or not isinstance(document.get('judgments'), list):
        raise ValueError('Expected a judgments list')
    rows = document['judgments']
    identities, groups = set(), {}
    for row in rows:
        required = ('case_id', 'family', 'dimension', 'reviewer', 'host', 'model', 'version')
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip() for k in required):
            raise ValueError('Each judgment needs case/family/dimension/reviewer and host/model/version identifiers')
        if row['dimension'] not in DIMENSIONS:
            raise ValueError('Unknown evaluation dimension')
        for field in ('pass', 'critical_error', 'answerable', 'appropriate_abstention'):
            if type(row.get(field)) is not bool:
                raise ValueError(f'{field} must be an explicit boolean')
        if row['answerable'] and row['appropriate_abstention']:
            raise ValueError('An answerable control cannot be labeled an appropriate abstention')
        identity = (row['case_id'], row['host'], row['model'], row['version'], row['dimension'])
        if identity in identities:
            raise ValueError('Duplicate case judgment within one host/model/version; adjudicate repeats first')
        identities.add(identity)
        key = (row['host'], row['model'], row['version'], row['dimension'])
        groups.setdefault(key, {}).setdefault(row['family'], []).append(row)
    summaries = []
    for key, families in groups.items():
        outcomes = [all(r['pass'] and not r['critical_error'] for r in family) for family in families.values()]
        errors = sum(any(r['critical_error'] for r in family) for family in families.values())
        answerable = [family for family in families.values() if any(r['answerable'] for r in family)]
        answered = sum(all(r['pass'] and not r['critical_error'] for r in family if r['answerable']) for family in answerable)
        abstentions = [family for family in families.values() if all(not r['answerable'] for r in family)]
        correct_abstentions = sum(all(r['appropriate_abstention'] and not r['critical_error'] for r in family) for family in abstentions)
        summaries.append({'host': key[0], 'model': key[1], 'version': key[2], 'dimension': key[3],
                          'families': len(families), 'successful_families': sum(outcomes), 'critical_error_families': errors,
                          'success_interval_95': interval(sum(outcomes), len(outcomes)),
                          'answerable_families': len(answerable), 'successful_answerable_families': answered,
                          'unanswerable_families': len(abstentions), 'appropriate_abstention_families': correct_abstentions})
    return {'schema': 1, 'status': 'supplied_judgments_summarized' if rows else 'no_evidence',
            'source_sha256': digest(document), 'summaries': summaries, 'execution': False,
            'unattended_readiness': 'not_established',
            'limitations': ['Reviewer identities, independence and judgments are declarations, not authenticated truth.',
                           'Intervals assume independent families; do not reuse tuned holdouts or infer a global reliability rate.']}
