"""Local release checks with public fixtures only. Never launch an agent or publish results."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version, PackageNotFoundError
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from time import monotonic
import xml.etree.ElementTree as ET

PLUGIN = Path(__file__).resolve().parents[1]
QUERIES = {
    'scanpy': 'scanpy', 'DESeq2': 'bio-differential-expression-deseq2-basics',
    'single cell clustering': 'bio-single-cell-clustering', 'pseudobulk': 'scanpy',
    'cell type annotation': 'bio-single-cell-cell-annotation',
    'spatial transcriptomics': 'bio-spatial-transcriptomics-spatial-statistics',
    'batch correction': 'bio-single-cell-batch-integration', 'gene set enrichment': 'bio-pathway-analysis-gsea',
    'survival analysis': 'bio-clinical-biostatistics-survival-analysis',
    'chromatin accessibility': 'bio-workflows-atacseq-pipeline',
    'BRA_MISSING_9ZYX': None, 'BRA_MISSING_9ZYX single cell': None,
}


def routing():
    import bra
    with (bra.REF / 'skill-index.tsv').open(encoding='utf8') as handle:
        rows = list(csv.DictReader(handle, delimiter='\t'))
    counts = Counter(r['pack'] for r in rows if bra.resolve(r)['source'] == 'match')
    results = []
    for query, expected in QUERIES.items():
        start = monotonic()
        result = bra.search(rows, query, limit=5)
        names = [m['name'] for m in result['matches'] if m['available']]
        ok = (expected in names and result['gap'] is None if expected else result['gap'] == 'unresolved_coverage')
        results.append(dict(query=query, ok=ok, seconds=round(monotonic()-start, 4),
                            rank=names.index(expected)+1 if expected in names else None, gap=result['gap']))
    return dict(pins=counts, indexed=len(rows), probes=results,
                ok=bool(rows) and sum(counts.values()) == len(rows) and all(r['ok'] for r in results))


def discovery():
    import numpy as np
    from sklearn.metrics import adjusted_rand_score
    from scipy.sparse import csr_matrix
    from bra_independent import discover
    scores = []
    for seed in (1, 2, 3):
        rng = np.random.default_rng(seed)
        truth = np.arange(360) % 3
        rates = np.full((360, 120), .6)
        for j in range(3):
            rates[truth == j, j*20:j*20+20] += 3
        counts = rng.poisson(rates)
        x = csr_matrix(np.log1p(counts / counts.sum(axis=1, keepdims=True) * 10000))
        labels, weights, _ = discover(x, [f'G{i}' for i in range(120)],
            [f'S{i//180}' for i in range(360)], [f'D{i//30}' for i in range(360)],
            n_features=90, n_pcs=10, neighbors=15, resolution=.5, top_genes=10, factors=3)
        scores.append(dict(seed=seed, ari=float(adjusted_rand_score(truth, labels)),
                           weights_ok=bool(weights.shape == (360, 3) and np.isfinite(weights).all())))
    return dict(positive_controls=scores, ok=all(r['ari'] >= .9 and r['weights_ok'] for r in scores))


def run_child(command):
    code = subprocess.run(command, cwd=PLUGIN).returncode
    return dict(ok=code == 0, exit_code=code)


def source_digest():
    """Fingerprint the shipped code, catalog and local references without recording paths."""
    sha = hashlib.sha256()
    for path in sorted(PLUGIN.rglob('*')):
        rel = path.relative_to(PLUGIN)
        if (rel.parts[0] not in ('tools', 'modules', 'skills', 'hooks', '.codex-plugin', '.claude-plugin')
                or any(p in ('__pycache__', '.pytest_cache', '.DS_Store') for p in rel.parts)
                or path.is_symlink() or not path.is_file()):
            continue
        sha.update(rel.as_posix().encode() + b'\0' + hashlib.sha256(path.read_bytes()).digest())
    return sha.hexdigest()


def preview_integrity(root):
    """Recheck extracted bytes. The external ZIP checksum anchors the manifest."""
    path = root / 'PREVIEW.json'
    if not path.exists():
        return dict(ok=True, filtered_archive=False)
    manifest = json.loads(path.read_text(encoding='utf8'))
    files = manifest['sha256']
    if not files or manifest.get('release_authorized') is not False:
        return dict(ok=False, filtered_archive=True)
    for name, expected in files.items():
        target = root / name
        if (not target.resolve().is_relative_to(root.resolve()) or target.is_symlink()
                or not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != expected):
            return dict(ok=False, filtered_archive=True)
    modules = root / PLUGIN.name / 'modules'
    bundled = {key for key, value in manifest['examples'].items() if value['bundled']}
    present = {p.parent.name for p in modules.glob('*/example.*')}
    examples = [p for p in modules.glob('*/example.*') if p.is_file()]
    ok = present == bundled and all(p.relative_to(root).as_posix() in files for p in examples)
    return dict(ok=ok, filtered_archive=True, commit=manifest['commit'], verified_files=len(files),
                bundled_examples=len(bundled), upstream_only=len(manifest['examples'])-len(bundled))


def tests():
    with tempfile.TemporaryDirectory() as folder:
        xml = Path(folder) / 'tests.xml'
        result = run_child([sys.executable, '-m', 'pytest', '-q', '--tb=short', '-p', 'no:cacheprovider',
                            'tools/tests', '--junitxml', str(xml)])
        if xml.exists():
            cases = ET.parse(xml).findall('.//testcase')
            counts = Counter(next((tag for tag in ('failure', 'error', 'skipped')
                                   if c.find(tag) is not None), 'passed') for c in cases)
            result.update(counts=counts, ok=result['ok'] and bool(cases) and counts['passed'] == len(cases))
        else:
            result['ok'] = False
        return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--report', type=Path, help='New JSON file outside production projects')
    args = parser.parse_args(argv)
    steps = {'preview_integrity': lambda: preview_integrity(PLUGIN.parent), 'portable_index': lambda: run_child([sys.executable, 'tools/build_skill_index.py', '--check']),
             'catalog': lambda: run_child([sys.executable, 'tools/build_catalog.py', '--check']),
             'python_tests': tests, 'skill_routing': routing, 'synthetic_discovery': discovery,
             'trajectory': lambda: run_child(['Rscript', '--vanilla', 'tools/tests/trajectory_smoke.R'])}
    if not args.execute:
        print(json.dumps({'execution': False, 'steps': list(steps)}))
        return 0
    if args.report and (args.report.exists() or not args.report.parent.is_dir()):
        parser.error('Choose a new report path in an existing directory')
    os.environ.setdefault('BRA_TAXONOMY_CACHE', 'off')
    os.environ.setdefault('LOKY_MAX_CPU_COUNT', '2')
    os.environ.setdefault('NUMBA_NUM_THREADS', '2')
    started = datetime.now(timezone.utc).isoformat()
    fingerprint = source_digest()
    checks = {}
    packages = {}
    for name in ('pytest', 'numpy', 'scanpy', 'anndata', 'scipy', 'scikit-learn', 'igraph', 'statsmodels', 'zarr', 'cellhint'):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    for name, step in steps.items():
        start = monotonic()
        try:
            checks[name] = step()
        except Exception as exc:
            print(f'{name}: {exc}', file=sys.stderr)
            checks[name] = {'ok': False, 'error': type(exc).__name__}
        checks[name]['seconds'] = round(monotonic()-start, 4)
    checks['unchanged_sources'] = {'ok': fingerprint == source_digest()}
    ok = all(item['ok'] for item in checks.values())
    output = json.dumps(dict(scope='Public development controls only', independent_validation=False,
                             started_utc=started, source_sha256=fingerprint, platform=platform.system(),
                             release_authorized=False, python=platform.python_version(), packages=packages,
                             checks=checks, ok=ok), indent=2, allow_nan=False)
    if args.report:
        with args.report.open('x', encoding='utf8') as handle:
            handle.write(output + '\n')
    print(output)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
