# Marker and synonym review

15 December 2026 · reference dictionary 0.5.3 · 121 states · 385 catalog synonym entries

Read [original supplements and atlas checks](supplements.md) first for the current disposition of each
open marker, signed countermarker results and source labels. The lineage reviews below preserve the first pass.

- [Myeloid](myeloid-review.md)
- [Fibroblast](fibroblast-review.md)
- [Mural](mural-review.md)
- [Endothelial](endothelial-review.md)
- [Dendritic](dendritic-review.md)
- [Mast](mast-review.md)
- [T cell](t_cell-review.md)
- [NK cell](nk_cell-review.md)
- [B and Plasma](b_and_plasma-review.md)
- [Host parenchyma](host_parenchyma-review.md)

## How to interpret the evidence

The goal is to trace each proposed marker and name to its source population. Evidence for differential expression
in one comparison cannot establish universal specificity, functional activity or cell ancestry. No new threshold
or change to the scorer follows from this review.

- **Article-supported** means a relevant observation in the paper text or figure description. This can include a broader cell population. Read the narrative for the precise scope.
- **Anchor list** means a symbol occurs in the archived list or row trace for the catalog's reference population. Other linked lists are reported separately. They can represent distinct biological states.
- **Unresolved** means that the checked sources did not establish a match. This can reflect a truncated list, missing supplement, old symbol or genuine mismatch. Retain the gene for review without declaring its absence in cells.
- **Countermarkers** retain their local role. Overlap with a linked list is a reason to inspect context. Neither omission from a positive list nor expression in a competitor verifies an exclusion. The archived lists generally do not provide negative discrimination evidence.
- **Anchor**, **alias** and **panel source** describe catalog roles. Identical references are printed once per state. A table label records the archived mapping, which sometimes differs from the article's prose. A dictionary hit only verifies that the label exists. A related population, broader name or shared programme does not establish exact synonymy.
- **Distinct comparator** marks a specific source label inappropriate for direct synonym transfer. Lookup keeps it for comparison and reports a gap if no other match remains. This changes retrieval guidance only. Existing cell labels, scoring and catalog contents remain intact.

## First-pass source provenance

[Original register](sources.md) and per-entry PubMed links identify the publications. The review used PubMed records,
selected PMC full-text passages and pre-existing published reference extracts. Some full texts were partial or unavailable.
Supplement checks reuse the archived extracts and their recorded sheet names or row numbers. Original spreadsheets
were not independently re-extracted. A row locator refers to the archived source convention. Source list order and
the number of matching genes are not confidence scores. No new expression analysis or benchmarking was performed.

The principal source files were published_taxonomies.yaml 3.0.0, base.yaml 1.1.0, finer_schemes.yaml,
packet/states.tsv, published_added_v5.tsv, published_added_v5_ocl_bam_lpm.tsv, published_added_hpa_v5.tsv,
published_added_v6.tsv, published_added_hpa_v6.tsv, gene_trace_cluster_map_v6.tsv and gene_trace_v6.tsv.
Where a v5 list and a subsequent draft differed, this review retained the earlier list for the current catalog.
HPA references denote the archived [Human Protein Atlas](https://www.proteinatlas.org/) class lists.
The [resource paper](https://pubmed.ncbi.nlm.nih.gov/34321199/) describes the resource and does not certify
each later release entry. [Stanford](https://pubmed.ncbi.nlm.nih.gov/43052431/) labels were checked against the
local release dictionary. The TAM crosswalk is local. Preserve the exact deposited names.

Symbol history considered includes [SEPP1 and SELENOP](https://www.ncbi.nlm.nih.gov/gene/6414),
[DDX58 and RIGI](https://www.ncbi.nlm.nih.gov/gene/23586), [NDUFA4L2 and COXFA4L2](https://www.ncbi.nlm.nih.gov/gene/56901)
and [LRMP and IRAG2](https://www.ncbi.nlm.nih.gov/gene/4033). Preserve printed strings for retrieval.
Use the [ontogeny nomenclature guidance](https://pubmed.ncbi.nlm.nih.gov/25033907/) when deciding how much
developmental information a myeloid name implies. The [DC3 study](https://pubmed.ncbi.nlm.nih.gov/32610077/)
illustrates why source names and developmental interpretation must be kept separate.

## First-pass questions revisited in the [supplement review](supplements.md)

- FIB.ACT.hypoxic_glycolytic — ANGPTL4, HK2
- END.CAP.inflammatory_cytokine — CXCL8, PTGS2, CXCL1
- MYL.MDM.complement_phagocytic — MERTK, MS4A4A
- MYL.MDM.hypoxic_angiogenic~spp1_hi — MMP14
- MYL.MDM.ifn1_antiviral — CMPK2, USP18
- MYL.MON.nonclassical_patrolling — FCER1G, ITGB2, LYN, PILRA, MTSS1
- MYL.NEU.ifn_antiviral — GBP2
- MYL.NEU.tumour_activated — BNIP3, NDRG1, DDIT4
- TCL.CD8.cytotoxic_effector — GZMA
- TCL.INN.nk_like_cytotoxic — PRF1
- NKC.ADP.memory_adaptive — KLRC3
- BPL.BGC.germinal_centre — RGS13, MS4A1, SERPINA9, MARCKSL1, HMGN1
- BPL.BGC.cell_cycle — UBE2C, BIRC5, NUSAP1, CENPF, PCNA
- HOS.NRN.cns_synaptic_neuron@cns — TUBB3, SCRT1, LRTM2
- HOS.HEP.periportal_gluconeogenic@liv — GATM, MTHFS
- HOS.HEP.pericentral_xenobiotic@liv — CYP3A4
- HOS.CHO.bipotent_progenitor@liv — TM4SF4, CLDN1, ANXA4, WWTR1, PROX1
- HOS.BAS.airway_stem_basal@lng — ALOX15
- HOS.AT0.alveolar_transitional_secretory@lng — NAPSA, SFTA2, SFTPD, ABCA3, SDR16C5
- HOS.ION.cftr_ion_transport@lng — ASCL3, CLCNKB, FOXI2, DMRT2, KCNH1, CLDN25, LY6L
- HOS.TUF.chemosensory@lng — POU2F3, TRPM5, SH2D6, AVIL, IL17RB, HPGDS
- HOS.SMG.serous_antimicrobial@lng — HP

This list concerns positive panel traceability only. It does not close remaining questions about negative markers,
ontology resolution or exact equivalence. When revisiting an entry, consult its source table with the original
cluster name first. Preserve uncertainty if the distinction does not change the biological conclusion.
