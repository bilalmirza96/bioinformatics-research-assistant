# Phase 17 · Solid tumor DNA, dendritic cells and atlas coverage

**Keep malignant status under review.** Matched single-cell and bulk genomes supported patient identity. The external RNA comparison supported ranking dendritic candidates. Neither established which RNA-profiled cells are malignant. The [aggregate record](phase17.json) includes missing comparisons. Exclude these studies and derivatives from future independent confirmation.

## Patient-level DNA validation

We used the [Funnell et al. processed data](https://zenodo.org/records/6998936) from breast and ovarian tumor models. For each donor we took the median total copy state across published single-cell DNA clones at each autosomal interval, giving clones equal weight. Within each cancer we intersected complete matching intervals across both assays and all donors, then ranked every bulk ReMixT genome for each single-cell profile by Spearman correlation. A strict first place requires beating every unrelated donor. There were no ties.

| Cancer | Matched first | Common bins | Median paired correlation | Median best unrelated |
|---|---:|---:|---:|---:|
| High-grade serous ovarian | 14/14 | 4,670 | 0.771 | 0.387 |
| Triple-negative breast | 11/11 | 4,562 | 0.837 | 0.402 |

These are separate assays from one study with potentially shared processing, including patient-derived xenografts. The comparison tests profile specificity in this collection. Published clones and bulk states are inputs. No host versus tumor sensitivity or specificity can be inferred. The outstanding test requires linked same-cell genomic calls and independently reviewed host controls from multiple solid tumor patients.

As an additional bulk control we compared [TCGA purity estimates](https://doi.org/10.1038/ncomms9971) from ABSOLUTE and ESTIMATE in 3,142 patients across 11 cancers. Within-cancer rank correlations ranged from 0.56 to 0.77. We retained the first primary sample per patient in barcode order before removing incomplete pairs. This compares two published estimators and supplies no cell labels or BRA classifier accuracy.

## External colorectal comparison

We trained a balanced [scikit-learn logistic regression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) (BSD-3-Clause, software_only for this fit) on the two [Phase 16 lung controls](phase16.md). It uses seven Scanpy identity scores from 916 dendritic and 5,453 monocyte/macrophage examples. After freezing 16 populations from all 10,694 tumor profiles in [GSE146771](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE146771), we compared the fitted decision score with the existing cDC2 score against the authors' annotations. The published 10x TPM file was used as supplied. XCR1 was missing from the colorectal feature list. The implementation checks that the shipped score agrees with a fresh training fit.

| DC group vs monocytes and macrophages | DC cells | Paired patients | cDC2 AUROC | Combined AUROC |
|---|---:|---:|---:|---:|
| All three | 373 | 9 | 0.604 | 0.908 |
| pDC | 29 | 6 | 0.106 | 0.989 |
| cDC2 | 274 | 8 | 0.800 | 0.861 |
| cDC1 | 70 | 9 | 0.463 | 0.966 |

Cell counts include all ten contributing patients, with 1,871 comparison cells from hM05 through hM13. AUROCs weight patients with both groups equally. The paired improvement for the pooled DC group was 0.305 (95% percentile interval 0.185–0.444, 2,000 patient resamples, seed 42). A cDC2 panel alone is a limited baseline for all DC types. RNA-derived labels share markers with the test. This does not measure subtype classification, DC3 separation or calibration. Keep the decision score advisory within plausible myeloid alternatives only.

## Fine-state coverage

We screened all 1,214 aggregate clusters across 36 [Human Protein Atlas tissue datasets](https://www.proteinatlas.org/humanproteome/single+cell/single+cell+type/data). Brain neurons and non-neurons are separate. We excluded 1,762 incomplete gene profiles and retained 18,398 complete unambiguous symbols. Scanpy used log1p nCPM, the full atlas as background and the S6 settings. We restricted comparisons to high or medium-high reliability clusters included in aggregation with an exact subtype mapping, eligible tissue and another mapped type from the same lineage in that tissue.

There were **179 comparisons in 27 tissue datasets covering 31 of 121 states**. The mean AUROC of 0.993 describes selected aggregate comparisons only. In 156 comparisons there was a single positive cluster. Only 14 had at least two clusters per side. Markers may inform both atlas labels and scores. Subtype names do not establish functional programs. Keep the 90 unmatched states open.

Capillary endothelium ranked poorly in pancreas (0.50) and fallopian tube (0.67), each with one positive. Naive CD8 in thymus scored 0.75 and memory B in stomach 0.89. Adrenal gland, brain neurons, colon, endometrium, placenta, rectum, retina, small intestine and testis lacked eligible comparisons. This atlas cannot establish generalization to all organs or patients.

## Offline replay

Use Python 3.12 with the Phase 16 validation environment and R. Set PYTHONPATH to the repository tools and plugin tools directories. From a separate data directory run the scripts below by absolute path. Pins in each script refer to files accessed 2026-12-15. Only aggregate results belong in Git.

- Run [replay_solid.py](../../tools/replay_solid.py) with hscn_clones.csv.gz from DLP/CNA, metacohort_clinical_data.tsv from bulk/metadata and all 25 bulk/remixt CSV files from the Zenodo archive in one directory. Save the [TCGAbiolinks object](https://raw.githubusercontent.com/BioinformaticsFMRP/TCGAbiolinks/f43e902d183671b165ff1eec94271c7e9b9719c9/data/Tumor.purity.rda) as purity.rda.
- Run [replay_dc.py](../../tools/replay_dc.py) with the Phase 16 lung data directory as its argument. Regenerate kim2 and zil2 there using replay_genomic.py with --study kim --out kim2 and --study zil --out zil2. In the current directory save the GSE146771_CRC.Leukocyte.10x Metadata and TPM text archives as Metadata.gz and TPM.gz. Start without crc17 for a fresh discovery.
- Run [replay_atlas.py](../../tools/replay_atlas.py) with the directory containing [cluster.zip](https://www.proteinatlas.org/download/tsv/rna_single_cell_cluster.tsv.zip) and [clusters.zip](https://www.proteinatlas.org/download/tsv/rna_single_cell_clusters.tsv.zip) as its argument. Updated upstream files require review.
