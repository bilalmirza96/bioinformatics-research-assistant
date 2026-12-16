"""Optional single-cell discovery adapter for approved BRA scripts only. No catalog dependency."""
from collections import defaultdict


def discover(log_expression, genes, study_ids, donor_ids, *, n_features, n_pcs, neighbors,
             resolution, top_genes, factors=None, refine=False, stable_children=False):
    """Return neutral population IDs, optional programme loadings and a descriptive record.

    Input is a QC-complete, nonnegative log-normalized cell-by-gene matrix within a
    prespecified scope. Row order is preserved. No reference projections or labels enter.
    """
    import numpy as np
    import scanpy as sc
    from anndata import AnnData
    from scipy import sparse

    n, width = log_expression.shape
    genes, study_ids, donor_ids = list(genes), list(study_ids), list(donor_ids)
    if n != len(study_ids) or n != len(donor_ids) or width != len(genes):
        raise ValueError('Align matrix rows with study and donor IDs and columns with genes')
    if any(not isinstance(v, str) or not v.strip() for seq in (study_ids, donor_ids, genes) for v in seq):
        raise ValueError('Use explicit study, biological donor and gene identifiers')
    if len(set(genes)) != width or top_genes < 1 or not 1 < neighbors < n:
        raise ValueError('Use unique genes and compatible ranking and neighborhood settings')
    values = log_expression.data if sparse.issparse(log_expression) else np.asarray(log_expression)
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError('Use finite nonnegative log-normalized expression')
    data = AnnData(X=log_expression)
    data.var_names = list(genes)
    data.obs['study'] = list(study_ids)
    sc.pp.highly_variable_genes(data, flavor='seurat', n_top_genes=n_features,
                                batch_key='study' if len(set(study_ids)) > 1 else None)
    selected = data.var.highly_variable.to_numpy()
    x = data[:, selected].copy()
    sc.pp.pca(x, n_comps=n_pcs, random_state=42)
    sc.pp.neighbors(x, use_rep='X_pca', n_neighbors=neighbors, random_state=42)
    sc.tl.leiden(x, key_added='population', flavor='igraph', directed=False,
                 resolution=resolution, random_state=42, n_iterations=2)
    labels = ['P' + str(v) for v in x.obs['population']]
    programmes, weights = [], None
    if factors is not None:
        import warnings
        from sklearn.decomposition import NMF
        from sklearn.exceptions import ConvergenceWarning
        model = NMF(n_components=factors, init='nndsvda', random_state=42)
        with warnings.catch_warnings():
            warnings.simplefilter('error', ConvergenceWarning)
            weights = model.fit_transform(x.X)
        for j, loading in enumerate(model.components_):
            order = np.argsort(-loading, kind='stable')[:top_genes]
            programmes.append({'id': f'F{j}', 'kind': 'programme',
                               'markers': {str(x.var_names[k]): {'loading': float(loading[k])}
                                           for k in order if loading[k] > 0}})

    populations = summarize(log_expression, genes, study_ids, donor_ids, labels, top_genes)
    findings = {'features_used': list(map(str, x.var_names)), 'studies': sorted(set(study_ids)),
                'method': {'clustering': 'Leiden', 'programme_factors': factors, 'seed': 42,
                           'n_features': n_features, 'n_pcs': n_pcs, 'neighbors': neighbors,
                           'resolution': resolution, 'top_genes': top_genes},
                'items': populations + programmes}
    if refine or stable_children:
        labels, findings = refine_populations(log_expression, genes, study_ids, donor_ids,
                                              labels, findings, stable_children=stable_children)
    return labels, weights, findings


def expression_binding(matrix, genes, studies, donors):
    """Bind the exact ordered input for later comparisons, without consulting any reference."""
    import hashlib
    import numpy as np
    from scipy import sparse
    from bra_records import digest
    x = sparse.csr_matrix(matrix, copy=True)
    x.sum_duplicates()
    x.eliminate_zeros()
    x.sort_indices()
    parts = [hashlib.sha256(np.ascontiguousarray(v)).hexdigest()
             for v in (x.indptr.astype('<i8'), x.indices.astype('<i8'), x.data)]
    return digest([x.shape, x.dtype.str, parts, list(genes), list(studies), list(donors)])


def discover_and_freeze(root, run, log_expression, genes, study_ids, donor_ids, *,
                        source_ids, lineage=None, tissue=None, blinded=False, cell_ids=None, **settings):
    """One handoff for approved scripts. Return row-aligned outputs and the frozen record hash."""
    import hashlib
    from bra_discovery import freeze
    genes, study_ids, donor_ids = map(list, (genes, study_ids, donor_ids))
    labels, weights, findings = discover(log_expression, genes, study_ids, donor_ids, **settings)
    findings['population_sha256'] = hashlib.sha256('\n'.join(labels).encode()).hexdigest()
    if cell_ids is not None:
        from bra_records import digest
        ids = list(cell_ids)
        if len(ids) != len(labels) or len(set(ids)) != len(ids):
            raise ValueError('Align unique cell IDs with matrix rows before freezing')
        findings['cell_order'] = digest(ids)
        findings['donor_order'] = digest(donor_ids)
        findings['expression_sha256'] = expression_binding(log_expression, genes, study_ids, donor_ids)
    if weights is not None:
        findings['weight_sha256'] = hashlib.sha256(weights.tobytes(order='C')).hexdigest()
    fingerprint = freeze(root, run, findings, source_ids=source_ids, lineage=lineage,
                         tissue=tissue, blinded=blinded)
    return labels, weights, fingerprint


def summarize(log_expression, genes, study_ids, donor_ids, labels, top_genes):
    import numpy as np
    from scipy import sparse
    n = log_expression.shape[0]
    labels = list(labels)
    # One sparse aggregation per study. Donors contribute equally within a study.
    studies = defaultdict(list)
    for i, study in enumerate(study_ids):
        studies[study].append(i)
    populations = []
    for label in sorted(set(labels)):
        effects, paired = {}, {}
        for study, indices in studies.items():
            pairs = defaultdict(lambda: [[], []])
            for i in indices:
                pairs[donor_ids[i]][int(labels[i] == label)].append(i)
            usable = [(a, b) for a, b in pairs.values() if a and b]
            paired[study] = len(usable)
            if not usable:
                continue
            coefficients = np.zeros(n)
            for outside, inside in usable:
                coefficients[inside] = 1 / (len(inside) * len(usable))
                coefficients[outside] = -1 / (len(outside) * len(usable))
            contrast = sparse.csr_matrix(coefficients.reshape(1, -1)) @ log_expression
            effects[study] = np.asarray(contrast.toarray() if sparse.issparse(contrast) else contrast).ravel()
        markers = {}
        if effects:
            mean = np.mean(list(effects.values()), axis=0)
            for k in np.argsort(-mean, kind='stable')[:top_genes]:
                if mean[k] <= 0:
                    break
                markers[str(genes[k])] = {'mean_difference': float(mean[k]),
                                         'by_study': {s: float(v[k]) for s, v in effects.items()}}
        populations.append({'id': label, 'kind': 'population', 'markers': markers,
                            'paired_donors': paired, 'cells': labels.count(label)})
    return populations


def refine_populations(matrix, genes, studies, donors, parents, findings, *, fixed=False, stable_children=False):
    """Experimental nested Leiden comparison. Never consult reference labels here."""
    import numpy as np
    import scanpy as sc
    from anndata import AnnData
    from sklearn.metrics import adjusted_rand_score

    parents = np.asarray(parents)
    studies, donors = np.asarray(studies), np.asarray(donors)
    if any(len(v) != matrix.shape[0] for v in (parents, studies, donors)) or len(genes) != matrix.shape[1]:
        raise ValueError('Align parent labels, studies, donors and genes to the discovery matrix')
    config = findings['method']
    labels = parents.tolist()
    audit = {}
    for parent in sorted(set(labels)):
        rows = np.flatnonzero(parents == parent)
        log = audit[parent] = {'cells': len(rows), 'trials': [], 'selected': None}
        if len(rows) <= max(config['neighbors'], config['n_pcs']):
            log['reason'] = 'small_parent'
            continue
        local = AnnData(X=matrix[rows])
        local.var_names = list(genes)
        local.obs['study'] = studies[rows]
        sc.pp.filter_genes(local, min_cells=2)
        if local.n_vars <= config['n_pcs']:
            log['reason'] = 'few_features'
            continue
        sc.pp.highly_variable_genes(local, flavor='seurat',
                                    n_top_genes=min(config['n_features'], local.n_vars),
                                    batch_key='study' if len(set(studies[rows])) > 1 else None)
        local = local[:, local.var.highly_variable.to_numpy()].copy()
        log['features'] = list(map(str, local.var_names))
        if local.n_vars <= config['n_pcs']:
            log['reason'] = 'few_variable_features'
            continue
        sc.pp.pca(local, n_comps=config['n_pcs'], random_state=42)
        sc.pp.neighbors(local, use_rep='X_pca', n_neighbors=config['neighbors'], random_state=42)
        for resolution in ([1.] if fixed else [.5, 1., 2.]):
            runs = []
            for seed in (42, 43, 44):
                sc.tl.leiden(local, flavor='igraph', directed=False, resolution=resolution,
                             random_state=seed, n_iterations=2)
                runs.append(local.obs.leiden.to_numpy().astype(str))
            stability = min(adjusted_rand_score(runs[i], runs[j])
                            for i, j in ((0, 1), (0, 2), (1, 2)))
            support = {}
            for child in sorted(set(runs[0].tolist())):
                ix = rows[runs[0] == child]
                support[child] = len(set(zip(studies[ix], donors[ix])))
            log['trials'].append({'resolution': resolution, 'min_ari': float(stability),
                                  'donors_per_child': support})
            accepted = set(support) if stability >= .8 and min(support.values()) >= 2 else set()
            if stable_children:
                scores = child_stability(runs)
                log['trials'][-1]['child_jaccard'] = scores
                accepted = {child for child, score in scores.items()
                            if score >= .8 and support[child] >= 2}
            if len(support) > 1 and accepted:
                log['selected'] = resolution
                log['retained'] = sorted(accepted)
                for i, child in zip(rows, runs[0]):
                    suffix = str(child) if child in accepted else 'residual'
                    labels[i] = parent + '/' + suffix
                break
        if log['selected'] is None:
            log['reason'] = 'no_supported_split'
    items = summarize(matrix, genes, studies.tolist(), donors.tolist(), labels, config['top_genes'])
    # A mixture of rejected siblings must not become a biological candidate.
    for item in items:
        if item['id'].endswith('/residual'):
            item['markers'] = {}
    programmes = [v for v in findings['items'] if v['kind'] == 'programme']
    import hashlib
    fingerprint = hashlib.sha256('\n'.join(labels).encode()).hexdigest()
    return labels, dict(findings, items=items + programmes, refinement=audit,
                        population_sha256=fingerprint,
                        method=dict(config, local_mode='fixed' if fixed else 'adaptive',
                                    stable_children=stable_children,
                                    local_seeds=[42, 43, 44], min_ari=.8, min_donors=2))


def child_stability(runs):
    """Minimum best Jaccard overlap of each seed-42 child across repeat partitions."""
    import numpy as np
    from sklearn.metrics.cluster import contingency_matrix

    overlaps = []
    for repeat in runs[1:]:
        counts = contingency_matrix(runs[0], repeat)
        union = counts.sum(axis=1)[:, None] + counts.sum(axis=0) - counts
        overlaps.append((counts / union).max(axis=1))
    return dict(zip(np.unique(runs[0]).tolist(), np.min(overlaps, axis=0).tolist()))
