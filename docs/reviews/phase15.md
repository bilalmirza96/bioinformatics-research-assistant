# Phase 15 · Reference scores after independent discovery

S6 now uses the bundled [comparison adapter](../../bioinformatics-research-assistant/tools/bra_s6.py) with the existing bioSkills annotation and K-Dense Scanpy workflows. No personal scorer path is needed. [Usage and input contract](../../bioinformatics-research-assistant/skills/references/discovery.md#s6-quantitative-comparison).

**Decision — retain descriptive scores and neutral population IDs.** These results support investigating reference agreement. They do not validate automatic annotation, every subtype, malignancy, or performance on unseen cohorts.

## Three public development cohorts

| Study | Input cells | Frozen populations | Positive panels scored / 121 | Countermarker panels | Cells in parent comparisons |
|---|---:|---:|---:|---:|---:|
| [Wu breast](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE176078) | 24,000 | 31 | 83 | 82 | 17,018 |
| [Pelka colorectal](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE178341) | 24,000 | 28 | 84 | 83 | 12,826 |
| [Darmanis brain](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE84465) | 3,589 | 23 | 89 | 88 | 2,498 |

Each cohort was processed separately using the public development samples from phases 11 and 14. The RNA profiles were log-normalized to 10,000 counts per cell. Discovery used 2,000 variable genes, 30 PCs, 15 neighbors and Leiden resolution 1. No reference features or author labels were supplied to discovery. Prior exposure to these studies precludes a claim of blinded external validation.

The annotation stage verified the ordered inputs against the freeze before consulting catalog 0.5.4-bra.1. [Scanpy score_genes](https://scanpy.readthedocs.io/en/stable/api/generated/scanpy.tl.score_genes.html) 1.12.6 used the full matrix in CSC format, 25 bins, 50 controls per bin, ctrl_as_ref=False and seed 42. The positive panel counts include overlays. Other panels lacked a compatible site, including 38 site-specific panels with no resolved breast site in the organ vocabulary. Repeated scoring from each freeze produced identical score hashes and aggregate metrics.

## Parent-lineage discrimination

For each non-overlay panel, compare its cell scores for cells of the published parent lineage against other included cells from the same donor. Average AUROC equally over eligible donors and panels in each lineage. Only donors with both classes contribute. A subtype panel can be poor at recognizing its broad parent even when it detects that subtype well. This does not test cluster assignment or estimate the probability that a label is correct.

| Parent | Breast | Colorectal | Brain |
|---|---:|---:|---:|
| B and plasma | .716 | .718 | — |
| Dendritic | .732 | .682 | — |
| Endothelial | .785 | .807 | — |
| Fibroblast | .732 | .789 | — |
| Mast | — | .909 | — |
| Mural | .932 | .968 | — |
| Myeloid | .782 | .786 | — |
| NK | .845 | .834 | — |
| T | .747 | .758 | — |
| Host parenchyma | — | — | .741 |

Dashes denote unassessed comparisons. The phase 13 mapping excludes Wu cancer and epithelial profiles and Pelka ambiguous epithelium, ILC and Schwann cells. No breast-specific epithelial comparator was available in the catalog. In brain the four CNS panels compare 600 glial, progenitor and neuronal profiles against immune and vascular cells, excluding 1,091 neoplastic profiles. Do not use these exclusions as a predictor of cancer status.

One within-donor permutation of the comparator labels gave .460–.519 across the 18 comparisons. This is a negative control, not a significance test. Colorectal END.CAP.lipid_transport (.433) and MYL.MDM.ifn1_antiviral (.451) were weak parent discriminators. Keep those findings visible without automatically deleting the panels or changing biological definitions.

## Secondary within-lineage checks

After inspecting parent results we compared 10 breast and four brain panels to related author subtype names within the same parent. AUROC ranged from .806 for nonclassical monocytes (seven eligible donors) to .994 for migratory dendritic cells (12). The neuron comparison had only two donors. These matches are approximate. Marker overlap with author annotations, shared datasets and post hoc selection can inflate agreement. No thresholds were fitted.

[Aggregate results](phase15.json) include individual panels, donor counts, comparator mappings, score hashes and 95% percentile intervals from 2,000 donor resamples for the summary contrasts. Intervals from few donors are unstable. These results do not cover all sites, rare states, assays or cross-study score calibration. The [malignant identity failure](phase14.md) remains open.

## Offline replay

Use the [validation environment](release-candidate.md) and a new output path for each run. Run from the folder containing the original [Wu and Pelka files](phase13.md) or the two [GSE84465 files](phase14.md). SCRIPT is the absolute path to tools/replay_s6.py in this checkout.

```sh
export NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=2
python "$SCRIPT" --study wu --out wu-s6
python "$SCRIPT" --study pelka --out pelka-s6
python "$SCRIPT" --study brain --out brain-s6
```

The runner checks source hashes, freezes and reloads local results, then scores before evaluating author labels. It writes local expression, cell bindings, scores, review and summary. Share only reviewed aggregate summaries. Source readers retain phase 13's suffix convention for duplicate symbols. Resolve duplicate biological features upstream for a new analysis. No private project inputs, weights or cell-level outputs are included in the repository.
