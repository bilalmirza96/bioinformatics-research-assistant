"""Audit whole-atlas coverage, lineage purity and reference scope from disjoint counts.

Software-only accounting check. Never changes assignments, selects a taxonomy, or
infers biological truth. See skills/internal/taxonomy/SKILL.md for the JSON contract.
"""
import argparse
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path


def count(value, field):
    if type(value) is not int or value < 0:
        raise ValueError(f'{field} must be a nonnegative integer')
    return value


def bounds(total, good, bad, unknown, threshold):
    needed = int(threshold * total) + 1
    if good + bad + unknown != total:
        raise ValueError('inconsistent correctness counts')
    return dict(n=total, required=needed, verified_agree=good, verified_disagree=bad,
                unverified=unknown, minimum_extra_correct=max(0, needed - good),
                lower=good / total if total else None,
                upper=(good + unknown) / total if total else None,
                status=('empty' if not total else 'below_target_even_if_remaining_correct'
                        if good + unknown < needed else 'numerical_target_met'
                        if good >= needed else 'insufficient_independent_evidence'))


def audit(data):
    if not isinstance(data, dict) or set(data) != {'total', 'unresolved', 'threshold', 'lineages'}:
        raise ValueError('expected total, unresolved, threshold, lineages')
    total = count(data['total'], 'total')
    unresolved = count(data['unresolved'], 'unresolved')
    if isinstance(data['threshold'], bool):
        raise ValueError('invalid threshold')
    threshold = Fraction(str(data['threshold']))
    rows = data['lineages']
    if not total or not 0 < threshold < 1 or not isinstance(rows, list) or not rows:
        raise ValueError('need positive total, threshold between zero and one and lineage rows')
    results = {}
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'name', 'assigned', 'checks'}:
            raise ValueError('each lineage needs name, assigned and checks')
        name = row['name']
        if not isinstance(name, str) or not name.strip() or name.strip().casefold() in seen:
            raise ValueError('empty or duplicate lineage')
        seen.add(name.strip().casefold())
        n = count(row['assigned'], 'assigned')
        good = bad = 0
        diagnostics = []
        if not isinstance(row['checks'], list):
            raise ValueError('checks must be a list')
        for c in row['checks']:
            if not isinstance(c, dict) or set(c) != {'source', 'kind', 'checked', 'agree', 'unrepresented'}:
                raise ValueError('invalid check fields')
            kind = c['kind']
            if kind not in ('source', 'shared', 'orthogonal', 'independent_adjudication'):
                raise ValueError('unknown evidence kind')
            if not isinstance(c['source'], str) or not c['source'].strip():
                raise ValueError('source is required')
            k, a, missing = [count(c[x], x) for x in ('checked', 'agree', 'unrepresented')]
            if a > k or missing > k - a or k > n:
                raise ValueError('invalid comparison counts')
            if kind == 'independent_adjudication':
                if good or bad or missing or not k:
                    raise ValueError('use one reconciled independent adjudication with represented labels')
                good, bad = a, k - a
            diagnostics.append(dict(c, agreement=a/k if k else None,
                                    comparable_agreement=a/(k-missing) if k > missing else None,
                                    coverage=k/n if n else None))
        results[name] = dict(bounds(n, good, bad, n-good-bad, threshold), diagnostics=diagnostics)
    assigned = sum(v['n'] for v in results.values())
    if assigned + unresolved != total:
        raise ValueError('assigned plus unresolved must equal the fixed denominator')
    good = sum(v['verified_agree'] for v in results.values())
    bad = sum(v['verified_disagree'] for v in results.values())
    overall = bounds(total, good, bad + unresolved, assigned-good-bad, threshold)
    overall['verified_disagree'] = bad
    overall['unresolved'] = unresolved
    passed = all(v['status'] == 'numerical_target_met' for v in [overall, *results.values()])
    return dict(strictly_greater_than=float(threshold), lineages=results, overall=overall,
                coverage=assigned/total, minimum_resolutions=max(0, overall['required']-assigned+bad),
                numerical_gate=passed, scope='Finite census only. Verify keys, independence and adjudication externally. No automatic scientific approval.')


def verify_moves(approved, observed):
    """Compare exact key and transition sets independently of row order."""
    def load(path):
        rows = {}
        fields = ['study', 'sample_id', 'cell', 'before', 'after']
        with path.open(encoding='utf-8', newline='') as handle:
            reader = csv.DictReader(handle, delimiter='\t')
            if reader.fieldnames != fields:
                raise ValueError(f'expected columns {fields}')
            for row in reader:
                if None in row or any(not v or v != v.strip() for v in row.values()):
                    raise ValueError('invalid move row')
                key = tuple(row[k] for k in fields[:3])
                if key in rows or row['before'] == row['after']:
                    raise ValueError('duplicate key or unchanged assignment')
                rows[key] = (row['before'], row['after'])
        return rows
    expected = load(approved)
    actual = load(observed)
    if not expected or expected != actual:
        raise ValueError('approval is empty or moves differ from approval')
    payload = json.dumps(sorted(expected.items()), separators=(',', ':')).encode()
    return dict(verified_moves=len(actual), transition_sha256=hashlib.sha256(payload).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('counts', type=Path)
    parser.add_argument('--require-target', action='store_true', help='exit 1 unless all numerical gates pass')
    parser.add_argument('--verify-moves', nargs=2, type=Path, metavar=('APPROVED', 'OBSERVED'),
                        help='check two exact transition TSVs, independently of the purity result')
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.counts.read_text(encoding='utf-8')))
        if args.verify_moves:
            result['moves'] = verify_moves(*args.verify_moves)
    except (ValueError, OSError, ZeroDivisionError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, allow_nan=False))
    return int(args.require_target and not result['numerical_gate'])


if __name__ == '__main__':
    raise SystemExit(main())
