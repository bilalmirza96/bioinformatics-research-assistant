"""Family-balanced calibration and paired evaluation of sealed categorical decisions."""
from collections import Counter, defaultdict
from math import fsum

from bra_validation import interval


def weighted(rows):
    sizes = Counter(r['family'] for r in rows)
    for row in rows:
        yield row, 1 / (len(sizes) * sizes[row['family']])


def mean(rows, value):
    return fsum(w * value(r) for r, w in weighted(rows)) if rows else None


def fit(rows):
    """Pooled adjacent violators with one unit of total weight per family."""
    levels = defaultdict(lambda: [0., 0.])
    for row, weight in weighted(rows):
        point = levels[row['confidence']]
        point[0] += weight * row['correct']
        point[1] += weight
    blocks = []
    for score, (success, weight) in sorted(levels.items()):
        blocks.append([score, score, success, weight])
        while len(blocks) > 1:
            a, b = blocks[-2:]
            if a[2] * b[3] <= b[2] * a[3]:
                break
            blocks[-2:] = [[a[0], b[1], a[2] + b[2], a[3] + b[3]]]
    return {'families': len({r['family'] for r in rows}), 'cases': len(rows),
            'single_outcome': len({r['correct'] for r in rows}) < 2,
            'single_score': len(levels) < 2,
            'blocks': [{'start': lo, 'end': hi, 'probability': s / n} for lo, hi, s, n in blocks]}


def predict(curve, score):
    if curve['single_outcome'] or curve['single_score']:
        return score
    blocks = curve['blocks']
    for left, right in zip(blocks, blocks[1:]):
        if score < (left['end'] + right['start']) / 2:
            return left['probability']
    return blocks[-1]['probability']


def reliability(rows, field):
    bins = defaultdict(list)
    for row, w in weighted(rows):
        bins[min(9, int(row[field] * 10))].append((row, w))
    table = []
    for i, points in sorted(bins.items()):
        mass = fsum(w for _, w in points)
        table.append({'lower': i / 10, 'upper': (i + 1) / 10, 'weight': mass, 'cases': len(points),
                      'confidence': fsum(r[field] * w for r, w in points) / mass,
                      'observed': fsum(r['correct'] * w for r, w in points) / mass})
    return {'brier': mean(rows, lambda r: (r[field] - r['correct']) ** 2),
            'ece': fsum(b['weight'] * abs(b['confidence'] - b['observed']) for b in table),
            'bins': table}


def family_outcomes(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['family']].append(r)
    return {key: all(r['correct'] for r in group) for key, group in groups.items()}


def summary(rows):
    outcomes = family_outcomes(rows)
    answered = [r for r in rows if not r['abstain']]
    controls = [r for r in rows if r['answerable']]
    unknown = [r for r in rows if not r['answerable']]
    return {'cases': len(rows), 'families': len(outcomes),
            'family_success': sum(outcomes.values()) / len(outcomes),
            'family_success_interval_95': interval(sum(outcomes.values()), len(outcomes)),
            'decision_accuracy': mean(rows, lambda r: r['correct']),
            'critical_error_families': len({r['family'] for r in rows if r['critical']}),
            'answerable_cases': len(controls), 'unanswerable_cases': len(unknown),
            'answerable_coverage': mean(controls, lambda r: not r['abstain']),
            'appropriate_abstention': mean(unknown, lambda r: r['abstain']),
            'answered_accuracy': mean(answered, lambda r: r['correct']),
            'raw': reliability(rows, 'confidence'), 'calibrated': reliability(rows, 'calibrated'),
            'critical_case_ids': sorted(r['id'] for r in rows if r['critical'])}


def evaluate(rows, curves, baseline, thresholds):
    groups = defaultdict(list)
    for r in rows:
        key = (r['dimension'], r['system'])
        curve = curves[r['dimension']][r['system']]
        groups[key].append(dict(r, calibrated=predict(curve, r['confidence'])))
    results = []
    for (dimension, system), group in sorted(groups.items()):
        base = groups[dimension, baseline]
        outcomes, reference = family_outcomes(group), family_outcomes(base)
        paired = {'won': sum(v and not reference[f] for f, v in outcomes.items()),
                  'lost': sum(not v and reference[f] for f, v in outcomes.items()),
                  'tied': sum(v == reference[f] for f, v in outcomes.items())}
        strata = defaultdict(list)
        for r in group:
            for field in ('lineage', 'tissue', 'primary_cancer', 'setting', 'study'):
                if r.get(field):
                    strata[field, r[field]].append(r)
            for cohort in r.get('cohorts', []):
                strata['cohort', cohort].append(r)
        slices = [{'field': field, 'value': value, 'families': len(family_outcomes(part)),
                   'cases': len(part), 'accuracy': mean(part, lambda r: r['correct']),
                   'brier': mean(part, lambda r: (r['calibrated'] - r['correct']) ** 2)}
                  for (field, value), part in sorted(strata.items())]
        risk = []
        for threshold in thresholds:
            def keep(r):
                return not r['abstain'] and r['calibrated'] >= threshold
            coverage = mean(group, keep)
            wrong = mean(group, lambda r: keep(r) and not r['correct'])
            risk.append({'threshold': threshold, 'coverage': coverage,
                         'risk': wrong / coverage if coverage else None})
        curve = curves[dimension][system]
        results.append(dict(summary(group), dimension=dimension, system=system,
                            calibration_families=curve['families'],
                            mapping='raw_fallback' if curve['single_outcome'] or curve['single_score'] else 'isotonic',
                            paired_vs_baseline=paired, strata=slices, risk_coverage=risk))
    return results
