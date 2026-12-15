"""Read Bilal's taxonomy as metadata. Never import a scoring module or infer a cell label."""
import json
import os
from pathlib import Path

GUIDE = Path(__file__).resolve().parents[1] / 'skills/internal/taxonomy/references'
DEFAULT = GUIDE / 'functional_taxonomy.json'
EDITION = '0.5.4-bra.1'


def catalog_path(source=None):
    """One resolution order for lookup and later authorized scoring."""
    return Path(source or os.getenv('BRA_TAXONOMY_JSON') or DEFAULT).expanduser().resolve()


def evidence_card(key, version, query=''):
    if version not in ('0.5.3', EDITION):
        return {'gap': f'Evidence notes cover 0.5.3 and {EDITION}. Review changes before reuse.'}
    heading = f'\n## {key}\n'
    for path in sorted(GUIDE.glob('*-states.md')):
        body = path.read_text(encoding='utf8').partition(heading)[2]
        if body:
            result = {'file': str(path.relative_to(GUIDE.parents[2])),
                      'note': body.split('\n## ', 1)[0].split('**Catalog evidence**')[0].strip(),
                      'status': 'curated_guidance_only'}
            review = path.with_name(path.name.replace('-states.md', '-review.md'))
            section = review.read_text(encoding='utf8').partition(heading)[2].split('\n## ', 1)[0]
            summary, _, records = section.partition('**Names and evidence**')
            if not records:
                return dict(result, gap='State review missing. Check the source population.')
            matched = [line for line in records.splitlines()
                       if line.casefold().startswith(f'- **{query.casefold()}** — ')]
            result.update(review_file=str(review.relative_to(GUIDE.parents[2])),
                          review=summary.strip(), matching_sources=matched,
                          comparator_only=bool(matched) and all(' · distinct comparator · ' in line for line in matched))
            supplement = GUIDE / 'supplements.md'
            try:
                checks = supplement.read_text(encoding='utf8').partition(heading)[2].split('\n## ', 1)[0].strip()
            except (OSError, UnicodeError):
                checks = ''
            if not checks:
                return dict(result, gap='Original table and atlas review unavailable for this state.')
            result.update(supplement_file=str(supplement.relative_to(GUIDE.parents[2])),
                          supplement_review=checks, countermarker_policy='context_only')
            updates = checks.partition('**Positive marker follow-up**')[2].partition('**Countermarkers')[0].strip()
            if updates:
                result['marker_follow_up'] = updates
                result['marker_disposition'] = updates.partition('.')[0]
                result['review'] = 'First pass. See marker_follow_up for current evidence.\n' + summary.strip()
            result['source_gaps'] = [line for line in checks.splitlines() if 'Gap —' in line]
            result['countermarker_observations'] = [
                line for line in checks.splitlines() if line.startswith('- ') and
                ('countermarker overlap ' in line or ' — ' in line and 'Gap —' not in line)
            ]
            return result
    return {'gap': 'No evidence note for this state ID.'}


def lookup(term, source=None):
    path = catalog_path(source)
    result = {'query': term, 'matches': [], 'assignment': None, 'version': None,
              'skill': 'skills/internal/taxonomy/SKILL.md',
              'literature_review': 'not_checked_by_lookup'}
    query = term.strip().casefold()
    if not query:
        return dict(result, status='gap', gap='Supply a state ID or source label.')
    try:
        catalog = json.loads(path.read_text(encoding='utf8'))
        version = catalog['version']
        if not isinstance(version, str) or not version.strip() or not catalog['lineages']:
            raise ValueError('Missing version or lineages')
        result.update(version=version, scope=catalog.get('scope'), catalog_path=str(path),
                      evidence_policy=catalog.get('evidence_policy'))
        hits = []
        for lineage, group in catalog['lineages'].items():
            for key, state in group['states'].items():
                names = {'id': key, **{f: state.get(f) for f in
                         ('label', 'display_name', 'stanford_label', 'tam_class', 'cl_parent')}}
                names['type_specimen'] = (state.get('type_specimen') or {}).get('state')
                fields = [k for k, v in names.items() if isinstance(v, str) and v.strip().casefold() == query]
                if any(s.get('state', '').strip().casefold() == query for s in state.get('synonyms', [])):
                    fields.append('synonym')
                if any(v.strip().casefold() == query for v in state.get('search_aliases', [])):
                    fields.append('search_alias')
                for group_name in ('candidate_names', 'comparators'):
                    if any(s['state'].strip().casefold() == query for s in state.get(group_name, [])):
                        fields.append(group_name)
                if fields:
                    hits.append({'id': key, 'lineage': lineage, 'matched_fields': fields, 'record': state})
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return dict(result, status='unavailable', gap=f'{type(exc).__name__}. Check BRA_TAXONOMY_JSON and the catalog format.')
    result['matches'] = []
    result['comparators'] = []
    for hit in hits:
        try:
            hit['evidence'] = evidence_card(hit['id'], version, query)
        except (OSError, UnicodeError):
            hit['evidence'] = {'gap': 'Local literature notes unreadable.'}
        record = hit['record']
        if version == EDITION:
            ranks = record.get('marker_evidence', {})
            hit['evidence'].update(marker_evidence=ranks,
                                   unresolved_markers=ranks.get('D', []),
                                   conflicting_markers=ranks.get('X', []),
                                   countermarker_conflicts=record.get('countermarker_conflicts', []),
                                   assignment_confidence='unassessed')
        if hit['matched_fields'] == ['comparators'] or (
                hit['matched_fields'] == ['synonym'] and hit['evidence'].get('comparator_only')):
            result['comparators'].append(hit)
        else:
            result['matches'].append(hit)
    hits = result['matches']
    if not hits and result['comparators']:
        return dict(result, status='gap', gap='The source population is a comparator only. Preserve its original name.')
    if not hits:
        return dict(result, status='gap', gap='No exact text match in state records. Check spelling, source and scope. Keep the original label.')
    if len(hits) == 1 and 'id' in hits[0]['matched_fields']:
        return dict(result, status='record_found', gap=hits[0]['evidence'].get('gap'))
    return dict(result, status='ambiguous' if len(hits) > 1 else 'candidate_only',
                gap='Text overlap cannot establish equivalence. Compare definitions, tissue and competing states.')
