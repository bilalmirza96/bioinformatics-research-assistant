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
    target = model.predict_proba(normalize(target_x))
    raw = target.max(axis=1)
    return {'candidates': model.classes_[target.argmax(axis=1)].tolist(), 'raw': raw.tolist(),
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
