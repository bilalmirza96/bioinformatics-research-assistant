"""Read Bilal's taxonomy as metadata. Never import a scoring module or infer a cell label."""
import os
from copy import deepcopy
from pathlib import Path

from bra_taxonomy_index import DEFAULT, GUIDE, edition_conflict, index, section
from bra_taxonomy_review import advise, attach_reviews, context_tissue, stopping

FILES = dict(zip('FIB MUR END MYL DEN MST TCL NKC BPL HOS'.split(),
                 'fibroblast mural endothelial myeloid dendritic mast t_cell nk_cell b_and_plasma host_parenchyma'.split()))
EDITION = '0.5.4-bra.1'


def catalog_path(source=None):
    """One resolution order for lookup and later authorized scoring."""
    return Path(source or os.getenv('BRA_TAXONOMY_JSON') or DEFAULT).expanduser().resolve()


def evidence_card(key, version, query=''):
    if version not in ('0.5.3', EDITION):
        return {'gap': f'Evidence notes cover 0.5.3 and {EDITION}. Review changes before reuse.'}
    stem = FILES.get(key.split('.')[0])
    if stem:
        path = GUIDE / f'{stem}-states.md'
        body = section(path, key)
        if body:
            plugin = Path(__file__).resolve().parents[1]
            result = {'file': str(path.relative_to(plugin)),
                      'note': body.split('\n## ', 1)[0].split('**Catalog evidence**')[0].strip(),
                      'status': 'curated_guidance_only'}
            review = path.with_name(path.name.replace('-states.md', '-review.md'))
            review_text = section(review, key)
            summary, _, records = review_text.partition('**Names and evidence**')
            if not records:
                return dict(result, gap='State review missing. Check the source population.')
            matched = [line for line in records.splitlines()
                       if line.casefold().startswith(f'- **{query.casefold()}** — ')]
            result.update(review_file=str(review.relative_to(plugin)),
                          review=summary.strip(), matching_sources=matched,
                          comparator_only=bool(matched) and all(' · distinct comparator · ' in line for line in matched))
            supplement = GUIDE / 'supplements.md'
            try:
                checks = section(supplement, key).strip()
            except (OSError, UnicodeError):
                checks = ''
            if not checks:
                return dict(result, gap='Original table and atlas review unavailable for this state.')
            result.update(supplement_file=str(supplement.relative_to(plugin)),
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
            if matched:
                result['review'] += '\n\n' + '\n'.join(matched)
            return result
    return {'gap': 'No evidence note for this state ID.'}


def _lookup(term, source, tissue):
    path = catalog_path(source)
    result = {'query': term, 'matches': [], 'assignment': None, 'version': None,
              'skill': 'skills/internal/taxonomy/SKILL.md',
              'literature_review': 'not_checked_by_lookup'}
    query = term.strip().casefold()
    if not query:
        return dict(result, status='gap', gap='Supply a state ID or source label.')
    try:
        indexed = index(path)
        catalog, names, states, _, _ = indexed
        version = catalog['version']
        if version == EDITION and edition_conflict(catalog):
            return dict(result, status='unavailable', version=version, catalog_path=str(path),
                        gap='Modified catalog shares the bundled version. Restore the pin or give the revision a distinct version before reusing notes.')
        result.update(version=version, scope=catalog.get('scope'), catalog_path=str(path),
                      evidence_policy=deepcopy(catalog.get('evidence_policy')), tissue=tissue or None)
        hits = [{'id': key, 'lineage': states[key][0], 'matched_fields': list(fields),
                 'record': deepcopy(states[key][1])} for key, fields in names.get(query, {}).items()]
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
        try:
            advise(hit, indexed, tissue)
        except (KeyError, TypeError, AttributeError, ValueError):
            return dict(result, matches=[], comparators=[], status='unavailable',
                        gap='Catalog relationship metadata is incomplete or malformed.')
        if hit['matched_fields'] == ['comparators'] or (
                hit['matched_fields'] == ['synonym'] and hit['evidence'].get('comparator_only')):
            result['comparators'].append(hit)
        else:
            result['matches'].append(hit)
    result['matches'].sort(key=lambda h: h['hierarchy']['site_fit'] == 'other_site')
    hits = result['matches']
    if not hits and result['comparators']:
        return dict(result, status='gap', gap='The source population is a comparator only. Preserve its original name.')
    if not hits:
        return dict(result, status='gap', gap='No exact text match in state records. Check spelling, source and scope. Keep the original label.')
    if len(hits) == 1 and 'id' in hits[0]['matched_fields']:
        return dict(result, status='record_found', gap=hits[0]['evidence'].get('gap'))
    return dict(result, status='ambiguous' if len(hits) > 1 else 'candidate_only',
                gap='Text overlap cannot establish equivalence. Compare definitions, tissue and competing states.')


def lookup(term, source=None, *, tissue=None, root=None):
    if not tissue:
        tissue = context_tissue(root or Path.cwd())
    result = _lookup(term, source, tissue)
    attach_reviews(result, root or Path.cwd())
    result['stopping_rule'] = stopping(result)
    return result
