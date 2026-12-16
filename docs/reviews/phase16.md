# Phase 16 · Genomic support and lineage-specific interpretation

**Keep malignant assignment under review.** The [annotation handoff](../../bioinformatics-research-assistant/skills/references/discovery.md#paired-genomic-evidence) accepts curated same-cell genomic evidence after discovery. It binds observations to local IDs and donors, reports conflicts and preserves unknowns. It does not call DNA variants or update the original populations.

[Aggregate results](phase16.json) and [offline replay](../../tools/replay_genomic.py) cover three new public cohorts and a repeated glioma control. These cohorts are now development evidence. Keep them and their derivatives outside future independent evaluations.

## New genotype comparison

We used [Rodriguez-Meira et al.](https://www.nature.com/articles/s41588-023-01480-1), [RNA counts](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE226340) and [TARGET-seq annotations](https://zenodo.org/records/8060602). Of 19,221 matched RNA profiles, 11,691 from 18 donors met the preselected exact-match criterion for either multihit TP53 (HOM or M2) or preleukemic cells. All other 7,530 profiles remain unresolved for this contrast. A targeted genotype is a comparator for this specific question. Preleukemic cells are not healthy controls.

| Comparator | Correct RNA predictions | Donor mean recall | 95% donor bootstrap | Donors with both groups only |
|---|---:|---:|---:|---:|
| Multihit | 6,854 / 7,927 | 85.3% | 75.0–94.6% | 85.8% |
| Preleukemic | 3,286 / 3,764 | 80.5% | 72.7–87.4% | 79.8% |

Five GroupKFold splits kept every sample from a donor together. We removed TP53 before normalization and used log1p counts per 10,000, L2 normalization and balanced logistic SGD with seed 42. Each comparator occurred in 15 donors. A secondary check restricted the summary to the 12 contributing both. The study provided curated targeted genotypes, which can include transcript evidence. This is within-study donor holdout, not independent DNA-only validation of general tumor classification. We used the genotype in training donors as the supervised label and never fed test genotypes to the expression model. Ingestion of the genotype labels themselves receives no accuracy credit.

## Paired DNA discordance control

Replaying the [previous brain tumor](phase14.md) linked 393 tumor clone and 450 host comparators. BRA flagged all 391 RNA disagreements and left 367 cells unresolved. This verifies accounting against the same published DNA clone assignments. It does not rescue RNA sensitivity or establish performance in another patient. The main remaining need is a new multi-patient solid tumor study with orthogonal same-cell genomic comparators and independently reviewed host controls.

## New lung tissue cohorts

Four weak activity signatures share genes across populations. The updated adapter keeps each activity intact and scores a separate existing identity panel for its parent. No genes were fitted to these test labels. For each entry below the left AUROC uses the activity panel to recognize the broad lineage. The right uses its linked identity panel for the same task.

| Activity and identity context | [Zilionis](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE127465) | [Kim](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) |
|---|---:|---:|
| Type I interferon / monocytes and macrophages | .529 → .981 | .598 → .985 |
| Interferon / fibroblasts | .592 → 1.000 | .421 → 1.000 |
| Interferon / dendritic cells | .524 → .844 | .511 → .916 |
| Lipid transport / endothelium | .465 → .957 | .542 → .995 |

Rounded to three decimals. We sampled 16,000 cells per cohort with seed 42 before using cell annotations. Zilionis tumor profiles use the supplied normalized matrix in deposited row order. Kim uses raw UMI counts matched by cell ID for LUNG_T samples only. Duplicate gene symbols were excluded before rescaling to 10,000 and log1p. The original discovery adapter froze 33 and 26 populations respectively before S6. Gene sets, scoring settings and random seed follow [Phase 15](phase15.md). No genomic status was inferred from lung cell types.

We compared 12,580 and 11,136 cells with mapped comparator labels. The replay defines every included label. Epithelial, ambiguous and unrepresented categories are excluded. Each comparison averages within-donor AUROCs over donors having both classes. Zilionis contributed seven patients. Kim contributed 11 primary tumor sample groups (10 for fibroblasts), using the sample identifier as donor proxy. The JSON reports 2,000 paired percentile bootstrap intervals in activity, identity and difference order. All eight differences were positive, including their lower interval endpoints.

In a harder secondary comparison restricted to dendritic versus monocyte/macrophage cells, dendritic identity AUROC fell to .712 and .769. Monocyte/macrophage identity achieved .898 and .850. The public annotations are expression-derived and can use the same markers. These tests measure broad lineage agreement. They cannot establish interferon response, lipid metabolism, origin, fine subtype accuracy or performance on malignant cells. Keep the two scores separate and preserve conflicting observations.

## Reproduce locally

Use the [validation environment](release-candidate.md) with R and Matrix for TARGET-seq. Set SCRIPT to the absolute path to tools/replay_genomic.py. Run from a folder containing the original compressed data for the chosen arm. Inputs are hash checked before parsing. Choose fresh output directories and keep cell-level artifacts local.

* target uses GSE226340_raw_gene_count_19221_cells.mtx.rdata.gz as target.rdata.gz and metadata_MPNAMLp53_with_index_genotype.revised.txt as target.txt.
* zil uses the original GSE127465 human gene names, human cell metadata and normalized human Matrix Market files.
* kim uses GSE131907_Lung_Cancer_cell_annotation.txt.gz and GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz as lung_cell_annotation.gz and lung_raw_UMI_matrix.gz.
* brain reuses the five original glioma files listed in Phase 14.

```sh
export NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=2
python "$SCRIPT" --study target --out target-results
python "$SCRIPT" --study zil --out zil-results
python "$SCRIPT" --study kim --out kim-results
python "$SCRIPT" --study brain --out brain-results
```
