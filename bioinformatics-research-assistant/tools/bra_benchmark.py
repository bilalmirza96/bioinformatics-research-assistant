"""Independent evaluation protocol. No agent, benchmark task or scientific analysis runner."""
from hashlib import sha256
import json
from pathlib import Path
import re

from bra_calibration import evaluate, fit
from bra_pan_lineage import STRATA
from bra_records import digest, load, local_path, locked, project, save
from bra_validation import DIMENSIONS

STAGES = ('freeze', 'seal', 'calibrate', 'evaluate')
SPLITS = ('calibration', 'holdout')
AXES = DIMENSIONS + ('identity', 'state', 'programme', 'function', 'location')
ABSTAIN = 'ABSTAIN'
PROTOCOL = 'bra-independent-1'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def checksum(value):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value)


def probability(value):
    return type(value) in (float, int) and 0 <= value <= 1


def identifiers(values):
    return (isinstance(values, list) and all(text(x) for x in values)
            and len(set(values)) == len(values))


PUBLIC_CASE_FIELDS = ('id', 'family', 'study', 'cohorts', 'source_sha256', 'dimension', 'split')


def manifest(doc):
    check(set(doc) - {'readiness'} == {'protocol', 'systems', 'scope', 'rubric', 'curator', 'baseline', 'thresholds',
                       'development_groups', 'cases', 'key_sha256'}, 'Unexpected or missing public manifest fields')
    check(doc.get('protocol') == PROTOCOL, 'Unknown independent evaluation protocol')
    check(all(text(doc.get(k)) for k in ('curator', 'scope', 'rubric', 'baseline')), 'Specify scope, rubric, curator and baseline')
    systems = doc.get('systems')
    check(isinstance(systems, dict) and len(systems) >= 2 and doc['baseline'] in systems,
          'Include a baseline and at least one candidate')
    for name, system in systems.items():
        check(text(name) and isinstance(system, dict) and set(system) == {
              'version', 'model', 'host', 'operator', 'config_sha256'} and all(text(system.get(k)) for k in
              ('version', 'model', 'host', 'operator')) and checksum(system.get('config_sha256')),
              'Pin each system, operator and configuration')
        check(system['operator'].casefold() != doc['curator'].casefold(), 'The curator must be independent of operators')
    thresholds = doc.get('thresholds')
    check(isinstance(thresholds, list) and thresholds and all(probability(t) for t in thresholds)
          and thresholds == sorted(set(thresholds)), 'Prespecify unique ascending thresholds between 0 and 1')
    hashes = doc.get('key_sha256', {})
    check(set(hashes) == set(SPLITS) and all(checksum(hashes.get(k)) for k in SPLITS)
          and hashes['calibration'] != hashes['holdout'],
          'Commit distinct private calibration and holdout key hashes')
    excluded = doc.get('development_groups')
    check(identifiers(excluded), 'Declare development study and cohort IDs, even if empty')
    cases = doc.get('cases')
    check(isinstance(cases, list) and cases, 'A frozen suite needs cases')
    owners, families, ids, axes = {}, {}, set(), {s: set() for s in SPLITS}
    development = {x.casefold() for x in excluded}
    for c in cases:
        check(isinstance(c, dict) and all(text(c.get(k)) for k in ('id', 'family', 'study'))
              and checksum(c.get('source_sha256')), 'Cases need IDs, families, studies and input hashes')
        check(set(c) <= set(PUBLIC_CASE_FIELDS) | set(STRATA),
              'Keep answers and reviewer material outside the public cases')
        check(c['id'] not in ids, 'Duplicate case ID')
        ids.add(c['id'])
        check(c.get('dimension') in AXES and c.get('split') in SPLITS, 'Unknown dimension or split')
        check(identifiers(c.get('cohorts')) and c['cohorts'], 'Declare study-qualified cohort or case-origin IDs')
        check(all(text(c[k]) for k in STRATA if k in c), 'Use string strata')
        family, split = c['family'], c['split']
        check(families.setdefault(family, split) == split, 'Family crosses splits')
        axes[split].add(c['dimension'])
        for token in [c['study'], *c['cohorts'], c['source_sha256'], family]:
            key = token.casefold()
            check(key not in development, 'Development material cannot enter independent evaluation')
            check(owners.setdefault(key, family) == family, 'Shared study, cohort or input must remain in one family')
    check(axes['calibration'] == axes['holdout'], 'Each dimension needs both calibration and holdout cases')
    if 'readiness' in doc:
        from bra_readiness import validate_profile
        validate_profile(doc)
    return doc


def seal(doc, spec):
    rows = doc.get('predictions')
    check(isinstance(rows, list), 'Supply a predictions list')
    required = {(c['id'], system) for c in spec['cases'] for system in spec['systems']}
    clean = []
    for row in rows:
        fields = {'case_id', 'system', 'answer', 'confidence'}
        if 'readiness' in spec and isinstance(row, dict) and 'operator_log' in row:
            from bra_readiness import validate_log
            validate_log(row['operator_log'])
            fields.add('operator_log')
        check(isinstance(row, dict) and set(row) == fields,
              'A prediction needs case_id, system, answer and numeric confidence')
        key = row['case_id'], row['system']
        check(key in required, 'Unknown or duplicate prediction')
        required.remove(key)
        check(text(row['answer']) and probability(row['confidence']), 'Invalid answer or confidence')
        clean.append(row)
    check(not required, 'Missing predictions. Record explicit abstentions instead of omitting cases.')
    return clean


def judged(doc, spec, predictions, split):
    check(doc.get('split') == split and text(doc.get('nonce')) and len(doc['nonce']) >= 32,
          'Expected the committed private answer key and nonce for this split')
    forbidden = {x['operator'].casefold() for x in spec['systems'].values()}
    check(text(doc.get('reviewer')) and doc['reviewer'].casefold() not in forbidden | {spec['curator'].casefold()},
          'Use an independent reviewer for adjudicated answers')
    cases = {c['id']: c for c in spec['cases'] if c['split'] == split}
    answers = {}
    for row in doc['answers']:
        key = row['case_id']
        check(key in cases and key not in answers, 'Unknown, repeated or wrong-split answer')
        accepted, critical = row['accepted'], row['critical']
        check(identifiers(accepted) and accepted and identifiers(critical) and not set(accepted).intersection(critical),
              'Supply disjoint acceptable and critical answer codes')
        check(ABSTAIN not in accepted or accepted == [ABSTAIN], 'Unanswerable cases accept ABSTAIN only')
        answers[key] = row
    check(answers.keys() == cases.keys(), 'Incomplete answer key')
    result = []
    for pred in predictions:
        key = pred['case_id']
        if key not in cases:
            continue
        answer, gold = pred['answer'], answers[key]
        result.append(dict(cases[key], system=pred['system'], confidence=pred['confidence'],
                           correct=answer in gold['accepted'], critical=answer in gold['critical'],
                           abstain=answer == ABSTAIN, answerable=ABSTAIN not in gold['accepted']))
    return result


def calibrate(rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(row['dimension'], {}).setdefault(row['system'], []).append(row)
    return {axis: {system: fit(group) for system, group in groups.items()} for axis, groups in grouped.items()}


def history(folder):
    chain = {}
    parent = None
    for stage in STAGES:
        path = folder / (stage + '.json')
        if not path.exists():
            continue
        entry = load(path)
        check(STAGES[len(chain)] == stage and entry['parent'] == parent and entry['stage'] == stage
              and entry['protocol'] == PROTOCOL, 'Evaluation history is missing or out of order')
        parent = entry['sha256']
        check(parent == digest({k: v for k, v in entry.items() if k != 'sha256'}), 'Evaluation history was modified')
        chain[stage] = entry
    return chain


def state(folder, chain):
    extra = {}
    if 'readiness_coverage' in chain.get('freeze', {}):
        extra['readiness_coverage'] = chain['freeze']['readiness_coverage']
    return {'protocol': PROTOCOL, 'suite': folder.name, 'completed': list(chain),
            'next': STAGES[len(chain)] if len(chain) < len(STAGES) else None,
            'commitments': {stage: entry['sha256'] for stage, entry in chain.items()},
            'unattended_readiness': 'not_established', 'automatic_adoption': False,
            'benchmark_tasks_executed': False, **extra}


def forbid_reuse(folder, spec, root):
    # Check declared origins in this project. No access to other projects or external cohorts.
    def origins(case):
        return {x.casefold() for x in [case['study'], case['family'], case['source_sha256'], *case['cohorts']]}
    incoming = set().union(*(origins(c) for c in spec['cases']))
    from bra_discovery import BASE, frozen
    for path in (root / BASE).glob('*/frozen.json'):
        record = frozen(root, path.parent.name)['payload']
        used = {v.strip().casefold() for v in record['origins'] + record['findings']['studies']}
        check(not used & incoming, 'Evaluation overlaps project discovery material. Use independent origins.')
    for path in folder.parent.glob('*/freeze.json'):
        if path.parent == folder or not (path.parent / 'calibrate.json').exists():
            continue
        prior = history(path.parent)['freeze']['payload']
        for case in prior['cases']:
            if case['split'] == 'holdout' and not (path.parent / 'evaluate.json').exists():
                continue
            check(not origins(case) & incoming, 'Previously revealed material in this project. Use a fresh suite.')


def run_stage(root, suite, action, source=None):
    root = project(root)
    check(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,79}', suite), 'Use a simple suite name')
    folder = local_path(root, 'bra/validation/' + suite)
    if action == 'status':
        check(source is None, 'Status has no input document')
        chain = history(folder)
        result = state(folder, chain)
        if 'evaluate' in chain and 'readiness' in chain['evaluate']['payload']:
            result['readiness'] = chain['evaluate']['payload']['readiness']
        return result
    check(action in STAGES and source and Path(source).is_file(), 'Supply the appropriate input via --from')
    with locked(root, 'validation'):
        chain = history(folder)
        check(state(folder, chain)['next'] == action, 'Stage already committed or out of order. See validation status.')
        implementation = {name: sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                          for name in ('bra_benchmark.py', 'bra_calibration.py', 'bra_validation.py',
                                       'bra_discovery.py', 'bra_readiness.py', 'bra_pan_lineage.py')}
        if chain:
            check(chain['freeze']['implementation'] == implementation,
                  'Restore the frozen evaluation code before continuing this suite')
        spec = chain.get('freeze', {}).get('payload')
        if spec:
            forbid_reuse(folder, spec, root)
        raw = Path(source).read_bytes()
        input_hash = sha256(raw).hexdigest()
        if action in ('calibrate', 'evaluate'):
            split = 'calibration' if action == 'calibrate' else 'holdout'
            check(input_hash == spec['key_sha256'][split], 'Private key does not match its frozen commitment')
        doc = json.loads(raw)
        check(isinstance(doc, dict), 'Expected a JSON object')
        if action == 'freeze':
            payload = manifest(doc)
            forbid_reuse(folder, payload, root)
        elif action == 'seal':
            check(doc.get('freeze_sha256') == chain['freeze']['sha256'], 'Predictions are for a different manifest')
            payload = seal(doc, spec)
        else:
            rows = judged(doc, spec, chain['seal']['payload'], split)
            if action == 'calibrate':
                payload = {'curves': calibrate(rows), 'reviewer': doc['reviewer']}
            else:
                curves = chain['calibrate']['payload']['curves']
                payload = {'reviewer': doc['reviewer'], 'baseline': spec['baseline'],
                           'summaries': evaluate(rows, curves, spec['baseline'], spec['thresholds']),
                           'limitations': ['Independence and blinding depend on curator declarations.',
                                           'Intervals assume independent families. Small slices are descriptive.',
                                           'No validation of untested systems or automatic promotion.']}
                if 'readiness' in spec:
                    from bra_readiness import scorecard
                    payload['readiness'] = scorecard(rows, spec, chain['seal']['payload'])
        record = {'stage': action, 'protocol': PROTOCOL, 'input_sha256': input_hash,
                  'implementation': implementation,
                  'parent': list(chain.values())[-1]['sha256'] if chain else None, 'payload': payload}
        if action == 'freeze' and 'readiness' in payload:
            from bra_readiness import coverage
            record['readiness_coverage'] = coverage(payload)
        record['sha256'] = digest(record)
        save(folder / (action + '.json'), record)
        chain[action] = record
        result = state(folder, chain)
        if action in ('calibrate', 'evaluate'):
            result['report'] = payload
        return result
