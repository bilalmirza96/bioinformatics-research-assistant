"""Persistent planning context derived from existing records, never an approval or analysis runner."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

RECORDS = ('project', 'intake', 'question', 'design', 'inspection')
CONTEXT = 'bra/experiment.json'


def read_object(path):
    if not path.exists():
        return {}
    value = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(value, dict):
        raise ValueError(f'{path}: expected a JSON object')
    return value


def context(root, patch=None, save=False):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Project root must be an existing directory')
    target = root / CONTEXT
    stored = read_object(target)
    if stored and stored.get('schema') != 1:
        raise ValueError('Unsupported experiment context schema; original file preserved')
    observations = dict(stored.get('observations', {}))
    history = list(stored.get('observation_history', []))
    if patch is not None:
        if not isinstance(patch, dict) or set(patch) != {'observations'} or not isinstance(patch['observations'], dict):
            raise ValueError('Context updates contain an observations object only')
        for key, fact in patch['observations'].items():
            if not isinstance(fact, dict) or not {'value', 'source', 'status'} <= fact.keys():
                raise ValueError(f'{key}: use value, source and status')
            if fact['status'] not in ('observed', 'declared', 'unknown') or not isinstance(fact['source'], str) or not fact['source'].strip():
                raise ValueError(f'{key}: name the source and use observed, declared or unknown')
            if (fact['value'] is None) != (fact['status'] == 'unknown'):
                raise ValueError(f'{key}: unknown facts use null; known facts need a value')
            if key in observations and observations[key] != fact:
                history.append({'field': key, 'previous': observations[key], 'replacement': fact})
            observations[key] = fact
    docs, sources, facts = {}, {}, {}
    for name in RECORDS:
        path = root / f'bra/{name}.json'
        docs[name] = read_object(path)
        if path.exists():
            sources[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).hexdigest()
        for key, value in docs[name].items():
            if key in ('samples', 'inputs'):
                continue
            unknown = value is None or (isinstance(value, str) and value.strip().lower() in ('', 'unknown', 'not stated', 'na'))
            facts[f'{name}.{key}'] = {'value': value, 'status': 'unknown' if unknown else 'declared',
                                      'source': f'bra/{name}.json#/{key}'}
    samples = docs['intake'].get('samples', [])
    if not isinstance(samples, list) or any(not isinstance(s, dict) for s in samples):
        raise ValueError('intake.samples must be a list of objects')
    inputs = docs['inspection'].get('inputs', [])
    if not isinstance(inputs, list) or any(not isinstance(i, dict) for i in inputs):
        raise ValueError('inspection.inputs must be a list of objects')
    for i, item in enumerate(inputs):
        for key, fact in item.get('facts', {}).items():
            if isinstance(fact, dict):
                facts[f'inspection.inputs.{i}.{key}'] = {
                    'value': fact.get('value'), 'status': fact.get('status', 'unknown'),
                    'source': f'bra/inspection.json#/inputs/{i}/facts/{key}',
                    'how': fact.get('how'), 'input': item.get('path')}
    conflicts = []
    for key, fact in observations.items():
        if key in facts and fact.get('value') != facts[key]['value']:
            conflicts.append({'field': key, 'record': facts[key], 'observation': fact,
                              'action': 'Resolve in the owning record; neither value is silently overwritten.'})
    # Preserve source rows rather than inventing specimen/aliquot links or merging patients across studies.
    hierarchy = [{k: s[k] for k in ('study', 'dataset', 'patient_id', 'specimen_id', 'aliquot_id',
                                   'sample_id', 'library_id', 'condition', 'timepoint', 'tissue',
                                   'batch', 'label_source') if k in s} for s in samples]
    old_sources = stored.get('sources', {})
    changed = sorted(k for k in set(old_sources) | set(sources) if old_sources.get(k) != sources.get(k)) if stored else []
    missing = [f'bra/{name}.json' for name in RECORDS if not (root / f'bra/{name}.json').exists()]
    snapshot = {'schema': 1, 'sources': sources, 'facts': facts, 'observations': observations,
                'observation_history': history,
                'sample_hierarchy': hierarchy, 'conflicts': conflicts,
                'missing_records': missing,
                'limits': ['Imported records are declarations, not independent verification.',
                           'Patient IDs are not reconciled across studies; sample links are copied, not inferred.',
                           'Context does not approve a design, validate data, or alter execution gates.']}
    if save:
        target.parent.mkdir(parents=True, exist_ok=True)
        # Atomic replacement protects the last complete snapshot; updates require an explicit CLI flag.
        with tempfile.NamedTemporaryFile(mode='w', dir=target.parent, delete=False, encoding='utf8') as f:
            temporary = Path(f.name)
            json.dump(snapshot, f, indent=2, ensure_ascii=False)
            f.write('\n')
        try:
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
    return dict(snapshot, saved=save, path=str(target), changed_sources=changed,
                next_action='Use existing facts; ask only about conflicts or missing facts needed for the selected method.')
