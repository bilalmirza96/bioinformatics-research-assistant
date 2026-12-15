"""Transparent local retrieval: phrase/token matching and curated synonyms, no model or network."""
import re
from pathlib import Path

STOP = set('a an the for of with and or to in on using use please perform run analysis analyze workflow data dataset how do i want'.split())
ALIASES = (
    ('differential expression', 'differential gene expression', 'deseq2', 'pydeseq2', 'edger'),
    ('single cell', 'single-cell', 'scrna', 'scrna-seq', 'scanpy'),
    ('quality control', 'qc', 'preprocessing'),
    ('batch correction', 'batch integration', 'integration', 'scvi', 'harmony'),
    ('cell annotation', 'cell type annotation', 'cell typing', 'celltypist'),
    ('gene set enrichment', 'pathway enrichment', 'gsea', 'gseapy'),
    ('survival analysis', 'cox regression', 'lifelines'),
    ('chromatin accessibility', 'atac', 'atac-seq'),
    ('spatial transcriptomics', 'spatial expression', 'squidpy'),
)


def normalize(text):
    return ' '.join(re.findall(r'[a-z0-9]+', text.casefold()))


def contains(text, phrase):
    return f' {normalize(phrase)} ' in f' {normalize(text)} '


def ranked_candidates(rows, query, resolve, deep=False):
    tokens = sorted(set(normalize(query).split()) - STOP)
    if not tokens:
        raise ValueError('Search needs a method, assay or task term, not only common words')
    aliases = sorted({term for group in ALIASES if any(contains(query, term) for term in group) for term in group})
    found, unavailable, truncated = [], [], []
    for row in rows:
        result = resolve(row)
        path = Path(result['path'])
        fields = [('name', row['name'], 12), ('description', row['description'], 5)]
        if result['available']:
            try:
                fields.append(('SKILL.md', path.read_text(encoding='utf8', errors='replace'), 2))
            except OSError:
                unavailable.append(str(path))
        else:
            unavailable.append(str(path))
        if deep and result['available']:
            ref = path.parent / 'references'
            files = sorted(ref.rglob('*.md')) if ref.is_dir() else []
            if len(files) > 20:
                truncated.append(str(ref))
            for file in files[:20]:
                try:
                    if file.stat().st_size > 200_000:
                        truncated.append(str(file))
                        continue
                    fields.append((str(file.relative_to(path.parent)), file.read_text(encoding='utf8', errors='replace'), 1))
                except OSError:
                    unavailable.append(str(file))
        score, reasons = 0, []
        for source, text, weight in fields:
            exact = contains(text, query)
            hits = [t for t in tokens if contains(text, t)]
            synonyms = [t for t in aliases if contains(text, t)]
            # Require original concepts together, or a recognized alternative term. Never fuzzy-match method names.
            if exact or len(hits) == len(tokens) or synonyms:
                contribution = weight * (10 * exact + len(hits) + min(3, len(synonyms)))
                score += contribution
                reasons.append({'field': source, 'matched_terms': hits, 'synonyms': synonyms,
                                'exact_phrase': exact})
        if score:
            found.append(dict(result, retrieval_score=score, match_reasons=reasons,
                              description=row['description']))
    found.sort(key=lambda r: (-r['retrieval_score'], r['pack'], r['name']))
    return found, {'mode': 'ranked_tokens_and_synonyms', 'query_terms': tokens,
                   'expanded_terms': aliases, 'full_skill_text': True, 'references_searched': deep,
                   'unreadable_paths': sorted(set(unavailable)), 'truncated_paths': truncated,
                   'limit': 'Ranking is retrieval relevance, not scientific eligibility or a probability.'}
