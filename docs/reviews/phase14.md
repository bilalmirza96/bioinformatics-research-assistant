# Phase 14 · Malignant identity under dataset shift

**Decision — withhold automatic tumor and host assignments.** These research controls test specific transfer models. They do not measure the accuracy of BRA as an assistant. A missing marker, an unmatched lineage, CellHint agreement or an RNA cluster alone cannot settle cancer status. Keep the measured cell state available even when cancer status remains unresolved.

## Independent study with paired DNA

We trained a binary RNA classifier on 3,589 cells from four patients in [Darmanis et al., GSE84465](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE84465). The source labels were Neoplastic and Regular. Plate and well linked metadata to counts. We froze predictions on 1,210 RNA profiles from a separate [scONE-seq study](https://doi.org/10.1126/sciadv.abp8901) before scoring. The target schema and marginal clone counts were known. No individual clone assignments, DNA values or Neftel labels entered the model. We used 18,237 unambiguous shared gene names.

Only 843 profiles matched both a DNA matrix column and a known deposited clone assignment in [GSE185269](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE185269). All come from **one patient**. We treated the study's three GBM clone labels as positive comparators and Normal cell as negative. These are the authors' clone assignments. We did not re-call DNA variants.

| Comparator | Called malignant | Called normal |
|---|---:|---:|
| GBM clone 1 | 0 | 15 |
| GBM clone 2 | 0 | 17 |
| GBM clone 3 | 2 | 359 |
| Normal cell | 0 | 450 |
| Unscored | 0 | 367 |

Sensitivity was 0.51% and specificity 100%. The model recovered 1,090 of 1,091 source positives in training. That fit provides no estimate of transfer accuracy. In parallel, BRA discovered 12 RNA populations without labels using 2,000 highly variable genes, 30 PCs, 15 neighbors and Leiden resolution 1. Adjusted Rand agreement with the four DNA groups was 0.174. A DNA group can contain multiple expression states. This statistic does not establish a biological name for any population.

Post hoc checks reused this patient. Centering each study independently recovered two positives. Per-gene standardization or switching to batch logistic regression on the original normalized features recovered zero. Each called all 450 normal comparators normal. Differences in assay, disease and composition remain confounded. Do not select thresholds on this case.

## Held-out marrow donors

In [van Galen et al., GSE116256](https://pubmed.ncbi.nlm.nih.gov/30827681/) the split used day-zero samples. We reserved every patient with a detected NPM1.W288fs transcript and all five healthy donors. Training used 9,977 cells with refined author labels from the other 11 patients. We removed NPM1 before normalization and retained 27,898 shared features. The split depends on mutation detection. This is a within-study holdout enriched for detectable mutation transcripts. It cannot establish sensitivity for all AML or substitute for paired DNA.

| Comparator | Correct / scored | Cell recovery | Equal donor recovery |
|---|---:|---:|---:|
| Targeted mutant transcript | 511 / 555 | 92.07% | 78.61% |
| Healthy marrow | 6,085 / 7,698 | 79.05% | 83.56% |

Positive recovery by patient was 33/42, 74/82, 102/105, 300/320 and 2/6. The 4,318 remaining AML profiles were unscored. Detection failure is ambiguous. Healthy false positives included 408/1,431 BM5-34p and 138/1,590 BM5-34p38n cells. Both fractions count as one donor. Refined-label agreement in the output is secondary and shares the training annotation procedure.

Exploratory refits included four healthy donors and tested the fifth. Across disjoint healthy tests there were 0, 2, 2, 111 and 47 false positives (162/7,698). Recovery on the same 555 positives ranged from 62.70% to 84.68%. These repeated positive tests cannot be pooled as independent observations.

## Reproduction and review

Both primary tests used scikit-learn balanced logistic SGD, seed 42, log1p counts per 10,000, L2 normalization per cell and the default decision boundary. Frozen predictions are bound to ordered cell identifiers. The evaluator rejects overlapping donor IDs and nonbinary lineage codes. Withheld calls remain in scored denominators. No inference treats cells as independent patients. Primary JSON reports matched byte for byte on macOS and Linux arm64. [Aggregate evidence](phase14.json) records the comparison counts and freeze digests. The digests check consistency, not authorship or blinding.

Use the [Python 3.12 validation environment](release-candidate.md) from the repository root. Place the following original compressed GEO files together. The scripts check pinned SHA-256 values. No download is automatic. Each output folder must be new. Keep cell-level freezes local.

* [GSE116256](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE116256) — GSE116256_RAW.tar
* GSE84465 — GSE84465_GBM_All_data.csv.gz and GSE84465_series_matrix.txt.gz
* GSE185269 — GBM_RNA_gene_counts_matrix.csv.gz, GBM_scWGS_normalized_counts_matrix.txt.gz and GBM_sample_annotation.csv.gz

```sh
python tools/replay_aml.py --archive "$DATA/GSE116256_RAW.tar" --out aml
python tools/replay_glioma.py --data "$DATA" --out glioma
for d in BM1 BM2 BM3 BM4 BM5; do
  python tools/replay_aml.py --archive "$DATA/GSE116256_RAW.tar" --hold-out-healthy "$d" --out "reserve-$d"
done
python tools/replay_glioma.py --data "$DATA" --scaling center --out centered
python tools/replay_glioma.py --data "$DATA" --scaling zscore --out standardized
python tools/replay_glioma.py --data "$DATA" --logistic --out batch-logistic
```

For independent adjudication, reserve new multi-patient cohorts before any further tuning. Have reviewers assess tumor evidence and unresolved cases without seeing model outputs. Report comparator coverage, errors and abstentions by donor, lineage, cancer and organ. Preserve conflicts and record the scope supported by each reviewer. These public controls cannot fill the locked ten-phase evaluation or authorize a production pilot.
