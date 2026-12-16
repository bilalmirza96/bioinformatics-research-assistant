"""Supervised benchmark control only. Keep frozen BRA discovery separate."""


def control(train_x, groups, donors, target_x, *, balanced=False):
    import numpy as np
    from sklearn.linear_model import SGDClassifier
    from sklearn.model_selection import GroupShuffleSplit
    from sklearn.preprocessing import normalize
    from bra_calibration import fit, predict

    groups, donors = np.asarray(groups), np.asarray(donors)
    train, calibration = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42)
                              .split(train_x, groups, donors))
    model = SGDClassifier(loss='log_loss', class_weight='balanced' if balanced else None, random_state=42, max_iter=1000)
    model.fit(normalize(train_x[train]), groups[train])
    probabilities = model.predict_proba(normalize(train_x[calibration]))
    rows = [{'family': str(donors[i]), 'confidence': float(p.max()),
             'correct': bool(model.classes_[p.argmax()] == groups[i])}
            for p, i in zip(probabilities, calibration)]
    curve = fit(rows)
    by_class = {}
    calibration_calls = model.classes_[probabilities.argmax(axis=1)]
    for label in model.classes_:
        subset = [row for row, candidate in zip(rows, calibration_calls)
                  if candidate == label]
        by_class[label] = fit(subset)
    target = model.predict_proba(normalize(target_x))
    raw = target.max(axis=1)
    candidates = model.classes_[target.argmax(axis=1)].tolist()
    estimates = []
    for label, score in zip(candidates, raw):
        local = by_class[label]
        unavailable = local['single_score'] or local['single_outcome'] or local['families'] < 2
        estimates.append(None if unavailable else float(predict(local, score)))
    return {'candidates': candidates, 'raw': raw.tolist(),
            'source_class_calibrated': estimates,
            'source_class_support': {str(k): {f: v[f] for f in ('families', 'cases', 'single_score',
                                                                 'single_outcome')}
                                     for k, v in by_class.items()},
            'calibration_scope': 'source_donors_only', 'balanced': balanced,
            'calibrated': [float(predict(curve, v)) for v in raw],
            'training_donors': len(set(donors[train])), 'calibration_donors': curve['families'],
            'calibration_informative': not (curve['single_outcome'] or curve['single_score']),
            'classes': model.classes_.tolist()}


def compare_controls(ordinary, balanced):
    """Report sensitivity to class weighting. No consensus label or malignancy inference."""
    from collections import Counter
    for key in ('cell_order', 'gene_hash'):
        if not ordinary.get(key) or ordinary[key] != balanced.get(key):
            raise ValueError('Align target cells and genes before comparing transfer controls')
    if len(ordinary['candidates']) != len(balanced['candidates']):
        raise ValueError('Different target sizes')
    pairs = Counter(zip(ordinary['candidates'], balanced['candidates']))
    return {'changed': sum(n for (a, b), n in pairs.items() if a != b),
            'transitions': [{'ordinary': a, 'balanced': b, 'cells': n}
                            for (a, b), n in sorted(pairs.items()) if a != b],
            'confidence_status': 'source_only', 'assigned_reference': None,
            'malignancy': 'unassessed'}


def malignancy_audit(author_status, candidates, *, abstention='OUT'):
    """Count false nonmalignant suggestions on independently supplied comparator labels."""
    from collections import Counter
    if len(author_status) != len(candidates):
        raise ValueError('Align author status and candidates')
    calls = Counter()
    for status, label in zip(author_status, candidates):
        if status not in ('malignant', 'nonmalignant', 'unknown'):
            raise ValueError('Keep unresolved or conflicting author calls unknown')
        calls[(status, 'withheld' if label == abstention else 'suggested')] += 1
    return {status: {action: calls[(status, action)] for action in ('withheld', 'suggested')}
            for status in ('malignant', 'nonmalignant', 'unknown')}


def audit_predictions(record, cell_ids, truth, families, *, threshold=.9):
    """Score a frozen transfer without relabeling conflicts. '?' is unscored, OUT withheld."""
    from collections import Counter
    from math import isfinite
    from bra_calibration import reliability
    from bra_records import digest

    payload = record['payload']
    ids, truth, families = list(cell_ids), list(truth), list(families)
    if record['sha256'] != digest(payload) or digest(ids) != payload['cell_order']:
        raise ValueError('Frozen predictions or cell order changed')
    pred = payload['candidates']
    fields = [] if payload.get('confidence_status') == 'unassessed' else ['raw', 'calibrated']
    if 'source_class_calibrated' in payload:
        fields.append('source_class_calibrated')
    if not ids or len(set(ids)) != len(ids) or not 0 <= threshold <= 1 or any(
            len(seq) != len(ids) for seq in [pred, truth, families, *(payload[k] for k in fields)]):
        raise ValueError('Check row counts, unique cell IDs and threshold')
    if any(not isinstance(x, str) or not x.strip() for seq in (ids, truth, families, pred) for x in seq):
        raise ValueError('Use explicit identifiers and comparator codes')
    if any(v is not None and (not isfinite(v) or not 0 <= v <= 1)
           for k in fields for v in payload[k]):
        raise ValueError('Require finite scores between zero and one, or missing values')
    known = [i for i, label in enumerate(truth) if label != '?']
    calls = [i for i in known if pred[i] != 'OUT']
    actual = Counter(truth[i] for i in known)
    suggested = Counter(pred[i] for i in calls)
    correct = Counter(pred[i] for i in calls if pred[i] == truth[i])
    groups = {}
    for name in sorted((set(actual) | set(suggested)) - {'MAL', 'OUT'}):
        n, m, hit = actual[name], suggested[name], correct[name]
        groups[name] = dict(support=n, suggested=m, correct=hit, precision=hit/m if m else None,
                            recall=hit/n if n else None, f1=2*hit/(m+n) if n else None)
    scores = {}
    for field in fields:
        rows = [dict(family=families[i], score=payload[field][i], correct=pred[i] == truth[i])
                for i in calls if payload[field][i] is not None]
        high = [i for i in calls if payload[field][i] is not None and payload[field][i] >= threshold]
        conflicts = Counter((truth[i], pred[i]) for i in high if truth[i] != pred[i])
        scores[field] = dict(reliability(rows, 'score') if rows else {'ece': None, 'brier': None},
                             scored=len(rows), unsupported=len(calls)-len(rows), selected=len(high),
                             errors=sum(conflicts.values()),
                             disagreements=[dict(author=a, candidate=b, cells=n)
                                            for (a, b), n in conflicts.most_common()])
    supported = [r['f1'] for r in groups.values() if r['support']]
    return dict(cells=len(ids), known=len(known), suggested=len(calls),
                coverage=len(calls)/len(known) if known else None,
                macro_f1=sum(supported)/len(supported) if supported else None,
                threshold=threshold, groups=groups, scores=scores, source=record['sha256'],
                missing_comparators=[g for g in groups if not groups[g]['support']],
                automatic_adoption=False)


def pair_control(train_x, groups, donors, target_x, baseline, pairs):
    """Exploratory sensitivity analysis on fixed competing groups. No inherited confidence."""
    import numpy as np
    from sklearn.linear_model import SGDClassifier
    from sklearn.model_selection import GroupShuffleSplit
    from sklearn.preprocessing import normalize

    groups, donors = np.asarray(groups), np.asarray(donors)
    train, _ = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42)
                    .split(train_x, groups, donors))
    initial = np.asarray(baseline, dtype=object)
    if len(initial) != target_x.shape[0]:
        raise ValueError('Align baseline with target rows')
    revised = initial.copy()
    seen, comparisons = set(), []
    for pair in pairs:
        if len(pair) != 2 or len(set(pair)) != 2 or seen.intersection(pair) or 'OUT' in pair:
            raise ValueError('Use disjoint pairs of distinct scored groups')
        seen.update(pair)
        rows = train[np.isin(groups[train], pair)]
        target = np.flatnonzero(np.isin(initial, pair))
        summary = {'pair': list(pair), 'considered': len(target), 'status': 'not_present'}
        comparisons.append(summary)
        if set(groups[rows]) != set(pair):
            summary['status'] = 'missing_training_group'
        elif len(target):
            model = SGDClassifier(loss='log_loss', class_weight='balanced', random_state=42, max_iter=1000)
            model.fit(normalize(train_x[rows]), groups[rows])
            revised[target] = model.predict(normalize(target_x[target]))
            summary.update(status='comparison_only', changed=int((revised[target] != initial[target]).sum()))
    return {'candidates': revised.tolist(), 'comparisons': comparisons,
            'confidence_status': 'unassessed', 'assigned_reference': None}
