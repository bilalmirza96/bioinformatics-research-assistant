"""Development diagnostics only. Author annotations enter after all partitions are frozen."""


def evaluate(labels, donors, truth, findings, catalog, tissue, *, unsupported=('EPI', 'MAL', 'OTH')):
    import numpy as np
    import pandas as pd
    from sklearn.metrics import adjusted_rand_score, precision_recall_fscore_support
    from bra_discovery import contrast, symbol_map, competing_evidence

    labels, donors, truth = map(np.asarray, (labels, donors, truth))
    if any(a.shape != labels.shape or a.ndim != 1 for a in (labels, donors, truth)):
        raise ValueError('Expected aligned one-dimensional inputs')
    if len(set(donors)) < 2 or '-' in truth:
        raise ValueError('Use multiple donors and reserve "-" for abstentions')
    aliases = symbol_map(catalog)
    baseline, competing = {}, {}
    for item in findings['items']:
        if item['kind'] != 'population':
            continue
        matches = contrast(item, catalog, None, tissue, aliases)[0]
        eligible = [m for m in matches if m['status'] == 'candidate_only']

        def rank(row):
            return len(row['specific_overlap']), len(row['shared']), row['panel_fraction']

        leaders = {m['id'].split('.')[0] for m in eligible if rank(m) == rank(eligible[0])}
        baseline[item['id']] = leaders.pop() if len(leaders) == 1 else '-'
        competing[item['id']] = competing_evidence(matches)['leading_candidate'] or '-'
    if set(labels) != set(baseline):
        raise ValueError('Population IDs do not match findings')
    table = pd.crosstab(labels, truth)
    cross = np.full(len(labels), '-', dtype=object)
    folds = [np.flatnonzero(donors == d) for d in sorted(set(donors))]
    for ix in folds:
        counts = table.subtract(pd.crosstab(labels[ix], truth[ix]), fill_value=0)
        winners = counts.eq(counts.max(axis=1), axis=0)
        lookup = counts.idxmax(axis=1).where((winners.sum(axis=1) == 1) & (counts.sum(axis=1) > 0), '-')
        cross[ix] = lookup.loc[labels[ix]].to_numpy()
    metrics = {}
    for name, predictions in [('majority_diagnostic', cross),
                              ('reference', np.array([baseline[v] for v in labels])),
                              ('competition', np.array([competing[v] for v in labels]))]:
        groups = [c for c in table.columns if name == 'majority_diagnostic' or c not in unsupported]
        if not groups:
            continue
        precision, recall, f1, _ = precision_recall_fscore_support(
            truth, predictions, labels=groups, average=None, zero_division=0)
        donor_scores = []
        for ix in folds:
            present = sorted(set(truth[ix]) & set(groups))
            if present:
                donor_scores.append(precision_recall_fscore_support(
                    truth[ix], predictions[ix], labels=present, average='macro', zero_division=0)[2])
        metrics[name] = dict(macro_f1=float(np.mean(f1)), donor_macro_f1=float(np.mean(donor_scores)),
                             coverage=float(np.mean(predictions != '-')), groups={})
        for j, group in enumerate(groups):
            mask = truth == group
            metrics[name]['groups'][group] = dict(precision=float(precision[j]), recall=float(recall[j]),
                                                   f1=float(f1[j]), n=int(mask.sum()),
                                                   coverage=float(np.mean(predictions[mask] != '-')))
    diagnostic = {}
    for group in table.columns:
        counts = table[group]
        diagnostic[group] = dict(best_cluster_f1=float((2 * counts / (table.sum(axis=1) + counts.sum())).max()),
                                 clusters=int((counts > 0).sum()),
                                 maximum_purity=float((counts / table.sum(axis=1)).max()),
                                 donors=int(len(set(donors[truth == group]))))
    return dict(ari=float(adjusted_rand_score(truth, labels)), clusters=len(table),
                partition=diagnostic, scores=metrics)


def transfer_control(matrix, donors, truth):
    import numpy as np
    from sklearn.linear_model import RidgeClassifier
    from sklearn.model_selection import GroupKFold
    from sklearn.metrics import classification_report

    donors, truth = np.asarray(donors), np.asarray(truth)
    predictions = np.empty_like(truth)
    for train, test in GroupKFold(5).split(matrix, truth, donors):
        model = RidgeClassifier(solver='lsqr', max_iter=40, tol=1e-3)
        model.fit(matrix[train], truth[train])
        predictions[test] = model.predict(matrix[test])
    return classification_report(truth, predictions, output_dict=True, zero_division=0)


def compare_frozen(records, cell_ids, donors, truth, catalog, tissue):
    """Check the common parent and row order before evaluating a saved comparison."""
    from bra_records import digest

    parent = records['freeze']
    if digest(list(cell_ids)) != parent['payload']['cell_order']:
        raise ValueError('Cell order differs from frozen discovery')
    results = {}
    for name, record in records.items():
        payload = record['payload']
        if digest(payload) != record['sha256']:
            raise ValueError('Changed discovery record')
        if name != 'freeze' and payload['parent'] != parent['sha256']:
            raise ValueError('Refinement uses a different parent')
        if len(payload['labels']) != len(cell_ids):
            raise ValueError('Cell count differs from frozen discovery')
        if name != 'freeze' and any(child.split('/')[0] != original for child, original in
                                    zip(payload['labels'], parent['payload']['labels'])):
            raise ValueError('Refinement moved cells across parent boundaries')
        results[name] = evaluate(payload['labels'], donors, truth, payload['findings'], catalog, tissue)
    return results
