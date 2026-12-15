"""Bounded PubMed discovery. No project text, names or identifiers go into requests."""
import datetime as dt
import json
from http.client import HTTPException
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from bra_records import archive_then_save, load, locked, project

TOPICS = {
    'atlases': '("cell atlas"[Title/Abstract] OR "cell atlases"[Title/Abstract]) AND humans[MeSH Terms]',
    'annotation': '("single-cell"[Title/Abstract] AND ("cell annotation"[Title/Abstract] OR "cell type nomenclature"[Title/Abstract]))',
    'methods': '(single-cell[Title] OR transcriptomics[Title]) AND (benchmark[Title] OR guidelines[Title] OR consensus[Title])',
    'notices': '(retraction of publication[pt] OR published erratum[pt] OR expression of concern[pt]) AND (single-cell[Title/Abstract] OR transcriptomics[Title/Abstract] OR atlas[Title])'
}
QUEUE = 'bra/literature-inbox.json'


def status(root, today=None):
    today = today or dt.date.today()
    inbox = load(root / QUEUE)
    history = load(root / 'bra/maintenance.json')
    handled = {str(r['pmid']) for r in history.get('updates', []) if r.get('pmid')}
    known = {str(r['pmid']) for r in load(root / 'bra/evidence.json').get('sources', []) if r.get('pmid')}
    open_items = [r for r in inbox.get('items', []) if r['pmid'] not in handled]
    last = inbox.get('last_complete_scan')
    due = not last or (today - dt.date.fromisoformat(last)).days >= 30 or bool(inbox.get('pending'))
    return {'scan_due': due, 'last_complete_scan': last, 'pending_topics': list(inbox.get('pending', {})),
            'awaiting_review': len(open_items), 'priority_items': sorted(open_items,
            key=lambda r: ('notices' not in r['topics'], r['pmid'] not in known))[:8],
            'network_used': False, 'automatic_adoption': False}


def request(endpoint, **params):
    url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/' + endpoint + '.fcgi?'
    url += urlencode(dict(params, db='pubmed', retmode='json', tool='BRA_literature_review'))
    time.sleep(0.4)
    with urlopen(url, timeout=15) as response:
        return json.loads(response.read(4000000))


def fetch(topic, start, end, offset, get):
    result = get('esearch', term=TOPICS[topic], datetype='edat', mindate=start.replace('-', '/'),
                 maxdate=end.replace('-', '/'), retstart=offset, retmax=100)['esearchresult']
    if result.get('errorlist') or result.get('ERROR') or result.get('warninglist', {}).get('phrasesignored'):
        raise ValueError('Search returned a source error')
    count, ids = int(result['count']), result['idlist']
    if count > 10000 or len(ids) != min(100, max(0, count - offset)):
        raise ValueError('Incomplete or oversized search window')
    if not all(isinstance(x, str) and x.isdigit() for x in ids):
        raise ValueError('Invalid PubMed identifier')
    records = get('esummary', id=','.join(ids))['result'] if ids else {}
    items = []
    for identifier in ids:
        doc = records[identifier]
        if not doc.get('title') or str(doc['uid']) != identifier:
            raise ValueError('Missing PubMed summary')
        items.append({'pmid': identifier, 'title': doc['title'], 'publication': doc.get('source'),
                      'date': doc.get('pubdate'), 'types': doc.get('pubtype', []),
                      'url': f'https://pubmed.ncbi.nlm.nih.gov/{identifier}/'})
    return items, offset + len(ids) < count


def scan(root, get=None, today=None):
    root = project(root)
    today = today or dt.date.today()
    with locked(root, 'maintenance'):
        overview = status(root, today)
        if not overview['scan_due']:
            return overview
        inbox = load(root / QUEUE, {'schema': 1, 'items': []})
        last = inbox.get('last_complete_scan')
        if not inbox.get('pending'):
            start = dt.date.fromisoformat(last) if last else today - dt.timedelta(days=30)
            inbox.update(start=start.isoformat(), through=today.isoformat(), pending=dict.fromkeys(TOPICS, 0))
        lookup = {r['pmid']: r for r in inbox['items']}
        failures = {}
        for topic, offset in list(inbox['pending'].items()):
            try:
                rows, more = fetch(topic, inbox['start'], inbox['through'], offset, get or request)
            except (OSError, HTTPException, KeyError, TypeError, ValueError, AttributeError) as exc:
                failures[topic] = type(exc).__name__
                continue
            for row in rows:
                item = lookup.setdefault(row['pmid'], dict(row, topics=[]))
                if topic not in item['topics']:
                    item['topics'].append(topic)
            if more:
                inbox['pending'][topic] += len(rows)
            else:
                del inbox['pending'][topic]
        if not inbox['pending']:
            inbox['last_complete_scan'] = inbox['through']
        inbox.update(items=list(lookup.values()), failures=failures)
        archive_then_save(root, QUEUE, inbox)
        return dict(status(root, today), network_used=get is None, failures=failures,
                    limit='Candidate metadata only. Review original sources, corrections and cohort overlap before changing any interpretation.')
