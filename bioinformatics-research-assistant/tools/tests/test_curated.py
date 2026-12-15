"""Opt-in offline conformance probes. These test named operations only."""
import hashlib
import os
from pathlib import Path
import sys
import pytest


def test_storage(tmp_path):
    ad = pytest.importorskip('anndata')
    np = pytest.importorskip('numpy')
    zarr = pytest.importorskip('zarr')
    values = np.arange(12).reshape(3, 4)
    a = ad.AnnData(np.log1p(values), layers={'counts': values.copy()})
    a.write_h5ad(tmp_path / 'a.h5ad')
    b = ad.read_h5ad(tmp_path / 'a.h5ad', backed='r')
    try:
        np.testing.assert_array_equal(b.layers['counts'], values)
        np.testing.assert_allclose(b.X[:], np.log1p(values))
    finally:
        b.file.close()
    path = str(tmp_path / 'a.zarr')
    zarr.create_array(path, data=values, chunks=(2, 2))
    np.testing.assert_array_equal(zarr.open_array(path, mode='r')[:], values)


def test_inference_and_split():
    np = pytest.importorskip('numpy')
    sm = pytest.importorskip('statsmodels.api')
    sklearn = pytest.importorskip('sklearn.preprocessing')
    fit = sm.OLS([1, 3, 5, 7], sm.add_constant([0., 1., 2., 3.])).fit()
    np.testing.assert_allclose(fit.params, [1, 2])
    from statsmodels.stats.multitest import multipletests
    q = multipletests([.01, .04, .03, .002], method='fdr_bh')[1]
    np.testing.assert_allclose(q, [.02, .04, .04, .008])
    scaler = sklearn.StandardScaler().fit([[1], [3]])
    np.testing.assert_allclose(scaler.transform([[101]]), [[99]])


def test_normalization():
    sc = pytest.importorskip('scanpy')
    import numpy as np
    a = sc.AnnData(np.array([[1., 3.], [2., 0.]]))
    a.layers['counts'] = a.X.copy()
    sc.pp.normalize_total(a, target_sum=100)
    sc.pp.log1p(a)
    np.testing.assert_allclose(a.X, np.log1p([[25., 75.], [100., 0.]]))
    np.testing.assert_array_equal(a.layers['counts'], [[1, 3], [2, 0]])


def test_kdense_pseudobulk(tmp_path, monkeypatch):
    root = os.getenv('BRA_TEST_KDENSE_CHECKOUT')
    if not root:
        pytest.skip('requires explicit trusted K-Dense checkout')
    sc = pytest.importorskip('scanpy')
    import numpy as np
    import pandas as pd
    scripts = Path(root).resolve() / 'skills/scanpy/scripts'
    for name, sha in [('pseudobulk.py', '2050b357a55a00eb91c9f80970465fdf464e601d2350ddaf774bed5d572b6da6'),
                      ('_common.py', '048948933c9fa6831520a512bce6e0a221e31352b6a1b2091d838e9460942e9f')]:
        data = (scripts / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != sha:
            pytest.fail('Review upstream changes before running ' + name)
        (tmp_path / name).write_bytes(data)
    monkeypatch.syspath_prepend(str(tmp_path))
    for name in ('_common', 'pseudobulk'):
        monkeypatch.delitem(sys.modules, name, raising=False)
    from pseudobulk import aggregate_counts
    obs = pd.DataFrame({'sample': ['a_b', 'a_b', 'a'], 'type': ['c', 'c', 'b_c'],
                        'donor': ['1', '1', '2']}, index=['x', 'y', 'z'])
    a = sc.AnnData(np.zeros((3, 2)), obs=obs)
    a.layers['counts'] = np.array([[1, 3], [2, 0], [9, 8]])
    counts, meta = aggregate_counts(a, ['sample', 'type'], metadata=['donor'])
    assert counts.columns.equals(meta.index)
    assert {r.donor: counts[k].tolist() for k, r in meta.iterrows()} == {'1': [3, 3], '2': [9, 8]}
    a.obs.loc['x', 'donor'] = '3'
    with pytest.raises(SystemExit):
        aggregate_counts(a, ['sample', 'type'], metadata=['donor'])
    del a.layers['counts']
    with pytest.raises(SystemExit):
        aggregate_counts(a, ['sample', 'type'])
