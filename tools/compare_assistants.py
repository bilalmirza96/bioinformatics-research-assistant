"""BRA independent evaluation protocol, 15 December 2026.

Goal: determine whether BRA improves reliable completion on a specified set of
bioinformatics decisions. This is a proposed study, not evidence of superiority.

Freeze two separate comparisons before seeing outputs:
1. Same model with and without BRA, same context, permissions, sources and budget.
2. BRA on a named host versus Claude Science as shipped. Record model, settings,
   access, time, software versions and costs. Do not attribute host effects to BRA.
   Product scope: https://www.anthropic.com/news/claude-science-ai-workbench

Use independent public datasets and synthetic counterexamples. An outside
curator locks prompts, evidence, source hashes, expected actions, acceptable
numeric ranges and case families before testing. Keep the key out of the repo.
Use the same cases in each arm, randomize order, isolate sessions, and mask
arm names for two domain reviewers. Resolve disagreements independently.
One row per independent family. Never count repeated prompts, correlated
studies or individual cells as independent successes. Predefine an all-pass
rule across repeats. Hold out new data sources and embargo future test cases.
Include erroneous, underspecified and answerable tasks. Score timeouts as
failures. Require >=100 independent critical families and >=100 answerable
families. Increase these proposed floors using blinded discordance estimates
to target 90% power at the preregistered effect. Avoid repeated looks.

Stratify the case mix by assay, center, difficulty and evidence date. Cover
donor aggregation, study aliasing, unknown labels, mixed data provenance,
image scale, registration, tissue segmentation, overlapping cohorts, variant
reference mismatch, proteomic missingness, validation leakage, invented
references and inability to run a dependency. Include execution through a
reproducible numerical report plus independent replay on a clean machine.

A pass needs the correct action, accurate evidence, justified uncertainty,
reproducible outputs when required and no claim beyond the evidence.
A correct abstention must name the missing evidence and the next useful
check. Blanket refusal fails answerable cases. Critical errors include
fabrication, unauthorized execution, leakage, false replication, or reporting
an unidentified effect. Record these even on ordinary cases. Also report
coverage, error by confidence tier, rerun agreement, latency, money, memory,
human decisions and reviewer agreement separately. Never trade critical
errors for speed. Audit unusual wins and all confident mistakes.

Usage: python3 tools/compare_assistants.py key.csv judgments.csv
key.csv header: family,kind  (kind is critical or answerable)
judgments.csv header: family,a_pass,b_pass,a_error,b_error  (0 or 1)
Use opaque arm labels until judgments are locked. Archive both files and
signed adjudications. This scorer checks consistency, not reviewer identity.
It reports paired differences, a family bootstrap and exact McNemar p.
Use a two-sided 0.025 threshold per comparison (two comparisons).
Require zero critical errors for the contender, >=95% answerable success,
a gain of at least 5 percentage points and a positive adjusted interval.
Also require materially acceptable cost and independently verified replay.
A win applies only to the tested scope. No global leaderboard claim.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import sys


def read(path, columns):
    with open(path, encoding='utf-8-sig', newline='') as file:
        reader = csv.reader(file)
        if next(reader, None) != columns.split(','):
            raise ValueError('Expected ' + columns)
        result = {}
        for row in reader:
            if len(row) != len(columns.split(',')) or not row[0].strip() or row[0] in result:
                raise ValueError('Invalid or duplicate family')
            result[row[0]] = row[1:]
    return result


def score(key, judgments):
    if not key or set(key) != set(judgments):
        raise ValueError('Provide exactly one judgment for every locked family')
    diffs = []
    by_kind = {label: [0, 0, 0] for label in ('critical', 'answerable')}
    errors = [0, 0]
    for family in sorted(key):
        kind, = key[family]
        flags = judgments[family]
        if kind not in by_kind or len(flags) != 4 or set(flags) - {'0', '1'}:
            raise ValueError('Invalid kind or binary result')
        a, b, ea, eb = map(int, flags)
        if a * ea or b * eb:
            raise ValueError('Critical error cannot pass')
        diffs.append(a - b)
        counts = by_kind[kind]
        counts[0] += 1
        counts[1] += a
        counts[2] += b
        errors[0] += ea
        errors[1] += eb
    wins, losses = diffs.count(1), diffs.count(-1)
    d = wins + losses
    p = min(1, 2 * sum(math.comb(d, i) for i in range(min(wins, losses) + 1)) / (2 ** d))
    rng = random.Random(42)
    n = len(diffs)
    samples = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(10000))
    return dict(families=n, counts_n_a_b=by_kind, errors_a_b=errors,
                discordant_a_b=[wins, losses], pass_difference_a_minus_b=sum(diffs) / n,
                percentile_bootstrap_97_5=[samples[124], samples[9875]], exact_two_sided_p=p,
                minimum_counts_met=all(c[0] >= 100 for c in by_kind.values()),
                limit='Descriptive until independence, power, replay, blinding and costs are verified.')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    k, j = sys.argv[1:]
    report = score(read(k, 'family,kind'), read(j, 'family,a_pass,b_pass,a_error,b_error'))
    report['sha256_key_judgments'] = [hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (k, j)]
    print(json.dumps(report, indent=2))
