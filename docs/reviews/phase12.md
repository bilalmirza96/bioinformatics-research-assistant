# Cross-study annotation and CellHint development review

**Decision.** Keep the existing discovery default. Offer CellHint after local populations freeze and use supervised transfer as a separate sensitivity analysis. Neither harmonization nor the confidence score warrants automatic assignment. No clinical use or release approval follows from these results.

## Discovery

Re-ran [the two development studies](phase11.md) from the same 24,000 log-normalized cells per study. The fresh runs reproduced every resolution-1 ID. This exercised the corrected discovery entry point after a regression that the previous saved-partition tests missed. For each arm we rebuilt the full Scanpy graph with the original settings and changed only Leiden resolution. Finer populations could cross old parent boundaries. Frozen IDs preceded candidate comparison.

| Study | Resolution | Clusters | Candidate macro F1 | NK recall | Candidate coverage |
|---|---:|---:|---:|---:|---:|
| Breast | 1 | 31 | .626 | .000 | .794 |
| Breast | 8 | 115 | .591 | .000 | .777 |
| Breast | 32 | 363 | .636 | .054 | .752 |
| Colorectal | 1 | 28 | .549 | .000 | .487 |
| Colorectal | 8 | 121 | .771 | .000 | .493 |
| Colorectal | 32 | 387 | .736 | .004 | .489 |
| Melanoma | 1 | 22 | .719 | .000 | .584 |
| Melanoma | 8 | 85 | .706 | .216 | .649 |

At resolution 8, author NK cells were a majority in at least one group in each development dataset. Both groups still failed to receive NK as the leading candidate. Dendritic recall rose from zero to 28% and 53% respectively. More clusters alone cannot resolve naming. On melanoma, abstention on author malignant cells fell from 98.0% to 81.5% as resolution increased. F1 uses the phase 11 competition definition. Coverage counts all evaluated cells receiving a candidate.

## CellHint 1.0.0

[CellHint](https://pubmed.ncbi.nlm.nih.gov/38134877/) harmonized the frozen Wu and Pelka labels on 30 shared PCs using 2,000 study-aware variable genes from intersecting feature names. Used cellhint.harmonize with reannotation, seed 42 and the shared representation. A repeated run reproduced every relation and cell row. Both datasets entered PCA, so this measures descriptive correspondence. No target predictions used this alignment.

| Resolution | Relation rows | NONE | UNRESOLVED | Linked | Comparable author pairs | Same broad group | BRA candidate conflicts |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 47 | 20 | 9 | 18 | 12 | 11 | 1 |
| 8 | 215 | 112 | 52 | 51 | 43 | 41 | 4 |

Rows may share a population. Compare each linked pair by its most frequent harmonized author label, excluding Wu MAL/HOS and Pelka EPI/OTH. The two finer discordant pairs were myeloid versus dendritic and T versus NK. Conflicts in BRA's own candidates are counted separately. This is a selected subset of links, so the ratio is unsuitable as an overall accuracy estimate.

## Supervised transfer controls

Fit scikit-learn SGDClassifier with logistic loss, seed 42, L2-normalized cell rows on common gene names, with and without balanced class weights. Collapse source MAL, HOS, EPI and OTH into OUT. OUT means no lineage suggestion. For development transfers train on the full opposite study. For external targets combine Wu and Pelka and use 70 training donors and 18 disjoint source calibration donors. No target labels entered fitting. Common features were selected by name, without expression-based target feature selection. Duplicate names received AnnData suffixes and ambiguous mappings remain a limitation.

| Target | Ordinary macro F1 | Balanced macro F1 | Ordinary NK recall | Balanced NK recall | Balanced NK precision |
|---|---:|---:|---:|---:|---:|
| Breast | .777 | .886 | .000 | .626 | .561 |
| Colorectal | .717 | .892 | .004 | .477 | .596 |
| Melanoma | .801 | .958 | .000 | .843 | .956 |
| Head and neck | .881 | .877 | unavailable | unavailable | unavailable |

These are supervised controls. F1 averages the shared mapped lineages for each comparison, with off-target calls counted as false positives. Do not compare F1 across different label sets. The melanoma balanced arm is a follow-up after inspecting ordinary transfer. Both head and neck arms were specified before scoring. Class weighting changed 135 melanoma and 128 head and neck predictions. Dendritic recall in head and neck rose from .745 to .980 but precision fell from .950 to .641.

## Confidence and malignancy

Fit donor-weighted isotonic calibration on source top-candidate correctness. Evaluate 10-bin expected calibration error (ECE) with equal sample-prefix or tumor weights on resolved cells receiving a lineage suggestion. Counts at the exploratory .90 threshold below are cell weighted. Prefixes may represent multiple samples per patient. These estimates do not establish patient-level calibration.

| Target | Arm | Raw ECE | Calibrated ECE | Correct among scores ≥ .90 | Author malignant cells given a lineage |
|---|---|---:|---:|---:|---:|
| Melanoma | Ordinary | .176 | .044 | 2367/2385 | 10/1257 |
| Melanoma | Balanced | .248 | .018 | 2640/2653 | 16/1257 |
| Head and neck | Ordinary | .144 | .146 | 1498/1545 | 1/2215 |
| Head and neck | Balanced | .073 | .180 | 2125/2629 | 3/2215 |

The malignancy audit only measures erroneous nonmalignant suggestions. A withheld suggestion cannot establish malignancy. No independent DNA-based classifier was tested. Use confidence for inspection only.

## External data and limits

* [GSE72056](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE72056) used 4,645 cells, with 548 unresolved cells excluded from scoring. Nonmalignant codes 1 through 6 map to TCL, BPL, MYL, END, FIB and NKC. Use author malignancy code 2 for MAL. Shared features numbered 17,821.
* [GSE103322](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE103322) used 5,902 cells, with 361 ambiguous, unsupported or unclassified excluded. Keep mutually exclusive cancer and noncancer flags. Map T, B, dendritic, endothelial, mast, macrophage and fibroblast to TCL, BPL, DEN, END, MST, MYL and FIB. Exclude the distinct -Fibroblast label and myocyte. No separate NK comparator. Shared features numbered 17,825.
* Used the deposited expression tables, assuming log2(TPM/10 + 1), inverted with exp2 minus one then scaled within cell to 10,000 and log1p transformed. Stripped outer single quotes on head and neck gene symbols. Platform, tissue, patient composition, ontology and author labels differ. Author labels are comparators and may contain errors. Reference publication overlap and patient independence have not been independently audited.
* [Per-lineage results](phase12-lineages.csv) contain development discovery and supervised transfer separately. The discovery competition uses descriptive candidate overlaps. The separate external S6 taxonomy scorer was not used. No private project data entered these experiments.
