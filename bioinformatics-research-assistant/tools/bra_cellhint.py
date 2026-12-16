"""Post-freeze CellHint comparison. Shared representations are transductive."""
from bra_records import digest


def harmonize(records, cell_ids, representation, *, candidates=None):
    """Each entry is a study's frozen payload/sha256 plus ordered cell IDs and shared coordinates."""
    import numpy as np
    import pandas as pd
    from anndata import AnnData

    if len(records) < 2 or set(records) != set(cell_ids) or set(records) != set(representation):
        raise ValueError('Use two or more matching frozen datasets, ID lists and coordinate blocks')
    coordinates, metadata, sources = [], [], {}
    for study, record in records.items():
        payload = record['payload']
        ids = list(cell_ids[study])
        labels = payload['labels']
        coords = representation[study]
        if isinstance(coords, pd.DataFrame) and list(coords.index) != ids:
            raise ValueError('Coordinate index differs from frozen cell order')
        block = np.asarray(coords)
        if digest(payload) != record['sha256'] or digest(ids) != payload['cell_order']:
            raise ValueError('Changed discovery or cell order')
        if len(set(ids)) != len(ids) or not ids or len(ids) != len(labels):
            raise ValueError('Use unique cell IDs and aligned labels within each study')
        if block.ndim != 2 or len(block) != len(ids) or not block.shape[1] or not np.isfinite(block).all():
            raise ValueError('Expected one finite shared coordinate vector per cell')
        if not all(isinstance(v, str) and v.strip() for v in [study, *ids, *labels]):
            raise ValueError('Missing study, cell or population IDs')
        sources[study] = payload.get('source_freeze', record['sha256'])
        coordinates.append(block)
        metadata.extend(zip([study] * len(ids), ids, labels))
    import cellhint
    from importlib.metadata import version

    frame = pd.DataFrame(metadata, columns=['study', 'cell_id', 'local_id'])
    frame.index = frame.index.astype(str)
    data = AnnData(obs=frame)
    data.obsm['X_shared'] = np.vstack(coordinates)
    result = cellhint.harmonize(data, dataset='study', cell_type='local_id', use_rep='X_shared',
                                random_state=42, reannotate=True)
    rows = result.reannotation
    if not rows.index.is_unique or set(rows.index) != set(frame.index):
        raise ValueError('CellHint did not return every input cell exactly once')
    if candidates is None:
        candidates = {study: {} for study in records}
    if set(candidates) != set(records):
        raise ValueError('Supply local candidates by study, using empty mappings for gaps')
    return {'review': review_links(result.relation, candidates),
            'version': version('cellhint'), 'sources': sources, 'relations': result.relation.copy(),
            'cells': frame.join(rows), 'status': 'comparison_only'}


def from_freeze(root, run, labels, cell_ids):
    """Bind the existing population and cell order hashes before comparison."""
    import hashlib
    from bra_discovery import frozen
    entry = frozen(root, run)
    findings = entry['payload']['findings']
    labels = list(labels)
    ids = list(cell_ids)
    if len(ids) != len(labels) or findings.get('cell_order') != digest(ids):
        raise ValueError('Missing or mismatched frozen cell order. Preserve the existing discovery.')
    if hashlib.sha256('\n'.join(labels).encode()).hexdigest() != findings.get('population_sha256'):
        raise ValueError('Local labels differ from the frozen populations')
    payload = {'labels': labels, 'cell_order': digest(ids), 'source_freeze': entry['sha256']}
    return {'payload': payload, 'sha256': digest(payload)}


def review_links(relations, candidates):
    """Retain every relation, including partial links and competing local candidates."""
    reviews = []
    for position, (_, row) in enumerate(relations.iterrows()):
        links = {study: row[study] for study in candidates}
        evidence = {study: candidates[study].get(label) for study, label in links.items()
                    if label not in ('NONE', 'UNRESOLVED')}
        groups = {v for v in evidence.values() if v}
        flags = []
        if 'NONE' in links.values():
            flags.append('unmatched')
        if 'UNRESOLVED' in links.values():
            flags.append('unresolved')
        if not all(evidence.values()):
            flags.append('missing_local_candidate')
        if len(groups) > 1:
            flags.append('conflicting_candidates')
        reviews.append(dict(row=position, links=links, evidence=evidence, flags=flags,
                            assigned_reference=None))
    return reviews
