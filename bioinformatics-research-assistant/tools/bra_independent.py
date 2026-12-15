"""Optional single-cell discovery adapter for approved BRA scripts only. No catalog dependency."""
from collections import defaultdict


def discover(log_expression, genes, study_ids, donor_ids, *, n_features, n_pcs, neighbors,
             resolution, top_genes, factors=None):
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
    findings = {'features_used': list(map(str, x.var_names)), 'studies': sorted(studies),
                'method': {'clustering': 'Leiden', 'programme_factors': factors, 'seed': 42,
                           'n_features': n_features, 'n_pcs': n_pcs, 'neighbors': neighbors,
                           'resolution': resolution, 'top_genes': top_genes},
                'items': populations + programmes}
    return labels, weights, findings


def discover_and_freeze(root, run, log_expression, genes, study_ids, donor_ids, *,
                        source_ids, lineage=None, tissue=None, blinded=False, **settings):
    """One handoff for approved scripts. Return row-aligned outputs and the frozen record hash."""
    import hashlib
    from bra_discovery import freeze
    labels, weights, findings = discover(log_expression, genes, study_ids, donor_ids, **settings)
    findings['population_sha256'] = hashlib.sha256('\n'.join(labels).encode()).hexdigest()
    if weights is not None:
        findings['weight_sha256'] = hashlib.sha256(weights.tobytes(order='C')).hexdigest()
    fingerprint = freeze(root, run, findings, source_ids=source_ids, lineage=lineage,
                         tissue=tissue, blinded=blinded)
    return labels, weights, fingerprint
