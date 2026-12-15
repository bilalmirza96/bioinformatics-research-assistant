"""Reviewable source drift and scheduled-review plans. Never auto-install or replace a study environment."""
import datetime as dt
from pathlib import Path

from bra_records import archive_then_save, digest, load, project, utc


def open_alerts(updates):
    # A routine unchanged scan cannot clear a prior withdrawal or correction.
    resolved = {u['resolves'] for u in updates if u.get('resolves')}
    return [dict(u, alert_id=digest(u)) for u in updates
            if u['classification'] in ('withdraw', 'requires_rerun', 'uncertain') and digest(u) not in resolved]


def affected_sources(root, evidence):
    alerts = open_alerts(load(root / 'bra/maintenance.json').get('updates', []))
    flagged = {u['source'] for u in alerts}
    pmids = {str(u['affected_pmid']) for u in alerts if u.get('affected_pmid')}
    return flagged | {s['id'] for s in evidence.get('sources', [])
                      if s.get('citation') in flagged or str(s.get('pmid')) in pmids}


def plan(root):
    from bra_literature import status
    root = project(root)
    history = load(root / 'bra/maintenance.json', {'updates': []})
    last = history.get('reviewed_on')
    today = dt.date.today()
    due = True
    if last:
        due = (today - dt.date.fromisoformat(last)).days >= 30
    return {'schema': 1, 'review_due': due, 'last_reviewed_on': last, 'literature': status(root),
            'open_alerts': open_alerts(history['updates']),
            'review_window': {'after': last, 'through': today.isoformat()},
            'sources': ['Selected method documentation and releases', 'Skill pack revisions and pinned documents',
                        'Corrections/retractions and independent comparisons relevant to the active question'],
            'actions': ['Retrieve changes within the source window when network work is authorized',
                        'Record unchanged sources as checked; do not mark an incomplete window complete',
                        'Prepare candidate updates, affected methods and required validation',
                        'Keep active study versions fixed; adopt changes only through an explicit project decision'],
            'scheduling': 'Plan only; no scheduler or background task is installed or armed',
            'automatic_installation': False}


def pins_diff(before, after):
    def parse(path):
        result = {}
        for line in Path(path).read_text(encoding='utf8').splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split()
            if len(parts) != 2 or parts[0] in result:
                raise ValueError('Pin files need unique name/hash pairs')
            result[parts[0]] = parts[1]
        return result
    old, new = parse(before), parse(after)
    return {'added': sorted(new.keys() - old.keys()), 'removed': sorted(old.keys() - new.keys()),
            'changed': sorted(k for k in old.keys() & new.keys() if old[k] != new[k]),
            'action': 'Review changed instructions and dependent workflows; no pins are replaced automatically.'}


def record(root, update):
    root = project(root)
    if not isinstance(update, dict) or not isinstance(update.get('updates'), list):
        raise ValueError('Expected updates list')
    for row in update['updates']:
        if not isinstance(row, dict) or any(not row.get(k) for k in ('source', 'observed_on', 'finding', 'classification')):
            raise ValueError('Each update needs source, observed_on, finding and classification')
        dt.date.fromisoformat(row['observed_on'])
        if row['classification'] not in ('unchanged', 'metadata_only', 'candidate', 'requires_rerun', 'withdraw', 'uncertain'):
            raise ValueError('Unknown maintenance classification')
        if row['classification'] != 'unchanged' and not row.get('affected_methods'):
            raise ValueError('Name affected methods or explicitly use ["unknown"] for a change')
    data = load(root / 'bra/maintenance.json', {'schema': 1, 'updates': []})
    known = {digest(row) for row in data['updates']}
    for row in update['updates']:
        identity = digest(row)
        if 'resolves' in row:
            prior = next((u for u in data['updates'] if digest(u) == row['resolves']), None)
            if (not prior or prior['source'] != row['source'] or prior['observed_on'] > row['observed_on']
                    or prior['classification'] not in ('withdraw', 'requires_rerun', 'uncertain')
                    or row['classification'] not in ('unchanged', 'metadata_only')):
                raise ValueError('Resolve an earlier alert explicitly with a reviewed disposition for the same source')
        if identity not in known:
            data['updates'].append(row)
            known.add(identity)
    if update.get('window_complete') is True:
        if not update.get('reviewed_on') or not update.get('checked_sources'):
            raise ValueError('A completed review window needs reviewed_on and checked_sources')
        dt.date.fromisoformat(update['reviewed_on'])
        data.update(reviewed_on=update['reviewed_on'], checked_sources=update['checked_sources'])
    data['recorded_at'] = utc()
    archive_then_save(root, 'bra/maintenance.json', data)
    return {'recorded_updates': len(data['updates']), 'adopted_updates': 0,
            'next_action': 'Use provenance impact to identify affected results; active versions and approvals are unchanged.'}
