# Phase 11 development comparison

The best combined candidate macro F1 came from adaptive whole splits plus competing evidence. Keep the default unchanged. Broad cluster agreement fell and NK recall stayed at zero. Neither cohort is an independent final test.

## Design

GSE176078 (Wu breast, 26 donors) and GSE178341 (Pelka colorectal, 62 donors), separately sampled with NumPy default_rng(20261216), 24,000 sorted indices each without replacement. Reused frozen global discoveries from 5d119ee, 10,000 counts per cell then log1p, 2,000 variable genes, 30 PCs, 15 neighbors, Leiden resolution 1, top 30 positive markers. Local variants reuse the same cells, gene order and global parents. See the discovery guide for settings. Individual child retention was added after seeing the first results.

## Candidate ranking and partition quality

| Study | Partition | Clusters | Broad ARI | Original F1 | Competition F1 | Competition donor F1 | Competition coverage |
|---|---|---:|---:|---:|---:|---:|---:|
| wu | freeze | 31 | 0.286 | 0.498 | 0.626 | 0.651 | 79.4% |
| wu | fixed11 | 74 | 0.234 | 0.511 | 0.641 | 0.639 | 76.3% |
| wu | adaptive11 | 79 | 0.192 | 0.525 | 0.652 | 0.654 | 73.8% |
| wu | retained11 | 124 | 0.118 | 0.389 | 0.484 | 0.454 | 43.0% |
| pelka | freeze | 28 | 0.244 | 0.549 | 0.549 | 0.538 | 48.7% |
| pelka | fixed11 | 52 | 0.238 | 0.549 | 0.549 | 0.539 | 48.7% |
| pelka | adaptive11 | 87 | 0.183 | 0.634 | 0.706 | 0.677 | 48.2% |
| pelka | retained11 | 131 | 0.095 | 0.517 | 0.593 | 0.552 | 31.7% |

Freeze is the original global partition. Fixed uses local resolution 1. Adaptive accepts the first stable whole split. Retained keeps stable individual children and withholds mixed residuals. A preliminary version allowed residual candidates (competition F1 0.645 and 0.759 respectively). That comparison was discarded because residuals mix rejected siblings.

Macro F1 averages over represented author groups excluding MAL, EPI and OTH for catalog comparisons. Predictions on those excluded cells can still count as false positives. Abstentions count as misses. Coverage includes all cells. Donor F1 averages within-donor macro F1 over present supported groups, weighting donors equally. ARI compares clusters to harmonized broad groups. Lower ARI can reflect finer subdivision. The majority diagnostic uses labels from other donors on a shared graph and is descriptive only.

## Separability control

Five-fold GroupKFold by donor within each study, RidgeClassifier with LSQR, max_iter 40, tol 0.001 on all log-normalized genes. The classifier learns from author labels. Its success cannot be attributed to BRA discovery.

| Study | Group | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| wu | BPL | 0.969 | 0.981 | 0.975 |
| wu | DEN | 0.891 | 0.778 | 0.831 |
| wu | END | 0.990 | 0.987 | 0.989 |
| wu | FIB | 0.938 | 0.957 | 0.948 |
| wu | HOS | 0.935 | 0.978 | 0.956 |
| wu | MAL | 0.988 | 0.953 | 0.970 |
| wu | MUR | 0.936 | 0.973 | 0.954 |
| wu | MYL | 0.951 | 0.979 | 0.964 |
| wu | NKC | 0.845 | 0.711 | 0.772 |
| wu | TCL | 0.971 | 0.983 | 0.977 |
| wu | macro avg | 0.941 | 0.928 | 0.934 |
| wu | weighted avg | 0.966 | 0.966 | 0.966 |
| pelka | BPL | 0.986 | 0.993 | 0.990 |
| pelka | DEN | 0.956 | 0.852 | 0.901 |
| pelka | END | 1.000 | 0.991 | 0.996 |
| pelka | EPI | 0.998 | 1.000 | 0.999 |
| pelka | FIB | 0.993 | 0.977 | 0.985 |
| pelka | MST | 0.982 | 1.000 | 0.991 |
| pelka | MUR | 0.975 | 0.994 | 0.985 |
| pelka | MYL | 0.981 | 0.988 | 0.984 |
| pelka | NKC | 0.917 | 0.655 | 0.764 |
| pelka | OTH | 0.980 | 0.602 | 0.746 |
| pelka | TCL | 0.970 | 0.986 | 0.978 |
| pelka | macro avg | 0.976 | 0.913 | 0.938 |
| pelka | weighted avg | 0.987 | 0.987 | 0.987 |

NK cells remained a minority in every adaptive cluster. Peak NK proportions were 21.7% and 9.0%. Review cross-parent neighborhoods next. Do not tune to expected cell counts. The author labels are imperfect comparators. Organ and cancer are confounded. No independent malignancy evaluation or cross-study validation is implied.

## Author label mapping

Wu uses celltype_minor with the first matching prefix in order. Pelka uses clMidwayPr exact matches.

~~~python
[('T cells','TCL'),('Cycling T','TCL'),('NKT','TCL'),('NK cells','NKC'),('B cells','BPL'),('Plasmablasts','BPL'),('Cancer','MAL'),('Endothelial','END'),('CAFs','FIB'),('PVL','MUR'),('Cycling PVL','MUR'),('DCs','DEN'),('Macrophage','MYL'),('Monocyte','MYL'),('Cycling_Myeloid','MYL'),('Luminal','HOS'),('Mature Luminal','HOS'),('Myoepithelial','HOS')]
{'Epi':'EPI','Plasma':'BPL','B':'BPL','TCD4':'TCL','TCD8':'TCL','Tgd':'TCL','TZBTB16':'TCL','Macro':'MYL','Mono':'MYL','Granulo':'MYL','Endo':'END','DC':'DEN','Fibro':'FIB','NK':'NKC','Mast':'MST','Peri':'MUR','SmoothMuscle':'MUR','ILC':'OTH','Schwann':'OTH'}
~~~
