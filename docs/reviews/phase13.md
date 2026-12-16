# Phase 13 · Transfer and calibration audit

A class-balanced source model improved nine-lineage macro F1 on a further colorectal study from 0.741 to 0.885. A follow-up comparison within three pairs reached 0.929 on the same data after inspecting errors. That last result needs a fresh test. Keep the comparison exploratory. This evaluates supervised transfer separately from discovery and CellHint.

## Study design

The two [development cohorts](phase11.md) provided 48,000 cells. As in [phase 12](phase12.md), a fixed group split assigns 70 study-qualified source donors to training and 18 to calibration. The new target was [GSE132465](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132465), with 63,689 cells from 23 patients. The label vocabulary was inspected before fitting. No target labels entered training. Sources and target share 27,415 gene names. Normalization uses log1p after scaling each cell to 10,000. Duplicate Pelka symbols receive AnnData suffixes. No generated suffix entered the common feature set, but 27 shared names had multiple source entries and the first was retained.

All transferred predictions were frozen before scoring. Unknown subtypes and enteric glia left 2,486 cells unscored. Epithelial cells were OUT comparators. Suggestions on them counted as false positives. OUT is a withheld nonmalignant suggestion. It cannot establish cancer status. See [the executable mapping](../../tools/replay_crc.py) for all groups. Author labels are imperfect comparators. Patient independence across publications was not independently audited.

| Model | Macro F1 | Tumor F1 | Normal F1 | NK precision / recall | cDC precision / recall |
|---|---:|---:|---:|---:|---:|
| Ordinary | .741 | .727 | .746 | undefined / .000 | .933 / .029 |
| Balanced | .885 | .855 | .913 | .967 / .342 | .855 / .488 |
| Pair follow-up | .929 | .904 | .944 | .893 / .670 | .871 / .656 |

All F1 columns average equally over the nine represented lineages. The 61,203 scored cells include 45,260 tumor and 15,943 normal cells. Macro F1 is a point estimate. Cells are nested within patients. No statistical significance claim is made. [Per-lineage counts and scores](phase13-lineages.csv) include the two earlier test cohorts. Blank metrics denote missing denominators.

A separate sensitivity analysis pooled FIB and MUR on both sides. Eight-group macro F1 was .724, .884 and .934 in table order. This changes the task and leaves the original nine-group comparison intact.

The follow-up reuses only source training donors. For each disjoint pair it fits a separate balanced logistic SGD classifier and rechecks cells initially assigned to either member. It compares NK versus T, dendritic versus other myeloid and fibroblast versus mural groups. It preserves OUT and other groups. It recovers 744 of 1,111 NK cells and 316 of 482 dendritic cells. Balanced predictions recovered 380 and 235. Pairwise rechecking reduced melanoma macro F1 from .958 to .952 and head and neck macro F1 from .877 to .873. Revised candidates inherit no confidence and are never promoted automatically.

## Why confidence still requires review

On the colorectal target, raw, pooled donor-calibrated and per-class donor-calibrated ECE for the balanced arm were .168, .012 and .019 respectively. Corresponding Brier scores were .0554, .0255 and .0251. The per-class estimate excludes 1,507 unsupported suggestions. Scores require multiple source calibration donors, score variation and both correctness outcomes for that class. Missing scores remain visible. Calibration errors use ten bins and equal family weights on scored non-OUT calls. Subsets differ.

The pooled score selected 40,314 suggestions at .90 or above, of which 458 disagreed with author labels. Of those, 337 were NK cells called T and 79 were dendritic cells called other myeloid. A low average calibration error can hide rare-group failures.

In the earlier head and neck probe, 498 of 504 such disagreements were author fibroblasts called mural. [An independent publication discussing GSE103322](https://pmc.ncbi.nlm.nih.gov/articles/PMC11549091/) describes ambiguity between myofibroblast and pericyte labels. The deposited vocabulary lacks a separate mural class. Preserve all 504 disagreements. The alternative class calibration worsened ECE from .180 to .287 there. No universal threshold or biological relabeling is supported.

## Offline replay from GEO

Use the [validation environment](release-candidate.md). Arrange the following public files in one data folder. The replay checks SHA-256 before parsing, reads only these inputs and refuses an existing output directory. It is a memory-intensive development tool. The first pass takes several minutes on the tested host. It never fetches files or runs an agent.

| GEO supplement | Local name |
|---|---|
| [GSE176078](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE176078) Wu BRCA scRNASeq archive | Extract the four files into wu/ |
| [GSE178341](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE178341) full c295v4 submit HDF5 | GSE178341.h5 |
| Same study, cluster and metatables CSV archives | GSE178341_cluster.csv.gz and GSE178341_metatables.csv.gz |
| [GSE132465](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132465) raw UMI matrix and annotation | GSE132465-counts.gz and GSE132465-meta.gz |

```sh
.venv/bin/python tools/replay_crc.py --data /path/to/public-inputs --out ../crc-replay
```

The replay uses the pinned HDF5 chunk layout to avoid expanding multi-gigabyte chunks in memory. Retain outputs locally. On the tested machine the replay from original input files reproduced all three complete prediction payloads exactly. Compare scores across platforms before expecting identical floating-point hashes.

| Arm | Prediction payload SHA-256 |
|---|---|
| Ordinary | b3ce5705ee000608456827e20f1f6774c51a49b79f59a13a0e7cffdf47edd294 |
| Balanced | b60d003d2d961ab558bb259badeb795204373ae275d59f0a385975cdc9f32cb8 |
| Pair | f1b8385d8703d3b6bedf257601134ee4d82b2e8c1624c9e70702250f22c36deb |
