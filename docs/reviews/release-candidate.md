# BRA 0.7.0-rc.5 · Research preview

This candidate supports supervised planning, skill retrieval, provenance and exploratory comparison. Keep clinical decisions, unattended execution and automatic biological assignments out of scope. The independent ten-phase evaluation and human expert review remain open. The local checks do not authorize release.

See [Phase 17](phase17.md) for the limits of patient DNA matching, the lung-trained dendritic comparison and untested atlas states.

## First use

Use the extracted repository root. The read-only commands below need Python 3.10+ and no project data.

```sh
plugin=bioinformatics-research-assistant
python3 "$plugin/tools/bra.py" describe
python3 "$plugin/tools/bra.py" doctor
python3 "$plugin/tools/bra.py" search "cell hint"
python3 "$plugin/tools/bra.py" method cellhint
```

A missing pack is reported separately from an unmatched search. A CellHint query with no dedicated skill should retain the coverage gap and name the published fallback. Set BRA_BIOSKILLS_ROOT and BRA_KDENSE_ROOT to the following checkouts or compatible installed pack directories. Review third-party content before use. BRA does not automatically install packages or execute retrieved skills.

| Dependency | Tested revision |
|---|---|
| [bioSkills](https://github.com/GPTomics/bioSkills/tree/d91ed3d563019e649dc854c56ccd62551359488a) | d91ed3d563019e649dc854c56ccd62551359488a |
| [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills/tree/c21d13b3cc2894680229ba9959a53281acb9200e) | c21d13b3cc2894680229ba9959a53281acb9200e |

The K-Dense revision used in testing is newer than the original skill pin header. All 738 indexed SKILL.md byte hashes matched. These checks cover the named documents only. The optional K-Dense pseudobulk test separately checks its two scripts.

```sh
export BRA_BIOSKILLS_ROOT="/path/to/bioSkills"
export BRA_KDENSE_ROOT="/path/to/scientific-agent-skills"
python3 "$plugin/tools/bra.py" doctor
python3 "$plugin/tools/build_skill_index.py" --check
```

The optional CRA integration uses CRA_PLUGIN_ROOT. Without it, certain registry and writing operations remain unavailable. Use the same Python environment for discovery and [S6 scoring](phase15.md).
The doctor command checks Scanpy package metadata. The optional legacy scorer path is diagnostic only. Local discovery, descriptive marker comparisons and CellHint are separate from S6 reference scoring.

## Reproduce the software checks

The validation lock was tested with uv and CPython 3.12 on Apple silicon. Other platforms and compilers need separate verification. Annoy may need C++ build tools. The lock pins Python distributions and their hashes. It does not pin OS tools, Python build backends, R, external packs or pretrained models.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python --require-hashes -r tools/validation-py312.lock
uv pip check --python .venv/bin/python
```

For the full suite install R 4.6 with slingshot 2.20.0 and tradeSeq 1.26.0 through Bioconductor including transitive dependencies. The smoke test also uses DelayedMatrixStats, sparseMatrixStats, dplyr, tidyselect and dichromat. See [tested R versions](../../tools/validation-R46.csv). Set R_LIBS to the installation directory when using a separate library. The replay alone does not use R. After reviewing the K-Dense scripts, run the following from the same shell. The report path must be new.

```sh
Rscript --vanilla tools/check_validation_r.R
export BRA_TEST_KDENSE_CHECKOUT="$BRA_KDENSE_ROOT"
.venv/bin/python "$plugin/tools/release_check.py" --execute --report ../bra-rc-check.json
```

A successful run covers portable indexing, catalog consistency, Python tests, skill hashes and retrieval probes, synthetic discovery and R trajectory controls. Skips fail the full suite. The status report preserves independent validation and release authorization as separate decisions. The [public transfer replay](phase13.md) is opt-in and uses only named GEO files. It writes cell-level predictions locally. Share aggregate reports only after review.

## Before distribution

* Review the [third-party inventory](../../THIRD_PARTY.md) and any unresolved upstream terms for the intended distribution. Do not bundle third-party executables, weights, private inputs or local credentials.
* Repeat the checks from the exact candidate archive. Record the archive SHA-256, environment, test counts and any skipped coverage.
* Keep the [independent validation protocol](../../bioinformatics-research-assistant/skills/references/validation-readiness.md) separate from software smoke tests. Require independent biological adjudication before claims of general accuracy. Document the populations, institutions and platforms covered.
* For issues include the version, operating system, reproduction steps and a small synthetic example. Redact local paths and never upload participant data or credentials. Report security-sensitive findings privately to the maintainer.

## Research preview package

The [malignant identity audit](phase14.md) excludes both experimental classifiers from automatic use. The full software checks also run on Debian 13 arm64 with CPython 3.12, R 4.5.0, slingshot 2.20.0 and tradeSeq 1.26.0. This Linux setup checks the trajectory adapters separately from the macOS R 4.6 inventory. No x86 or Windows claim is made.

From a reviewed checkout use Python 3.12 to build locally.

```sh
python tools/build_preview.py --out ../BRA-preview.zip
python -m zipfile -e ../BRA-preview.zip ../BRA-preview
```

The builder uses committed HEAD. Keep the printed ZIP digest separately. Run the checks above from the new extraction. PREVIEW.json ties the source commit to file hashes and the inclusion decision for each example. The release check verifies listed bytes and rejects unexpected module examples. Verify the ZIP digest before extraction since a manifest shipped inside the same ZIP cannot authenticate it.

The preview retains 13 content-pinned examples and converts 44 others to upstream references. Terms and sources remain visible. The complete source checkout still contains those examples. Review retained code and notices for the intended distribution, including SoupX and maxstat usage snippets. The packaging filter does not supply rights clearance. A passing check never publishes, tags or approves a release.
