# BRA scoring dictionary and evidence ladder

Edition 0.5.4-bra.1 · 15 December 2026 · derived from functional_taxonomy.json 0.5.3
with schema 0.5.2. [Dictionary](functional_taxonomy.json) · [Source rows by state ID](supplements.md)

## What to trust first

Frame the exact question first. For a name, check the deposited source definition and current Cell Ontology parent. For identity, start with a curated human organ atlas and compare the nearest alternative. For a tumour state, prioritize disease-, site- and assay-matched human studies. For location use spatial evidence. For function or origin look for direct functional or lineage evidence. A healthy lung atlas can establish a macrophage parent without resolving a metastatic TAM state.

Use the [HCA annotation guidance](https://www.humancellatlas.org/wp-content/uploads/2025/02/250225_HCA-Metadata-and-File-Preparation-Instructions_published_v1.1.1.pdf) and [Cell Ontology](https://obofoundry.org/ontology/cl.html) for definitions and provenance. Start with [HLCA](https://github.com/LungCellAtlas/HLCA_reproducibility), [CellTypist](https://github.com/Teichlab/celltypist_wiki) or [the tonsil atlas](https://github.com/massonix/HCATonsilData) as appropriate. Follow the repository to the original tables. Prefer a direct result with a relevant comparator over a larger but less relevant source. Check species, donors, tissue, platform, label resolution and effect direction. A derivative atlas, paper and repository sharing donors contribute one body of evidence.

## Confidence in a specific claim

This is a BRA reporting convention, separate from inherited E grades. No numeric probability, extra approval or universal validation requirement applies.

| Tier | Evidence | Decision |
|---|---|---|
| A · high | Independent matching human cohorts agree, with a second measurement appropriate to the claim | Prefer this interpretation in the supported setting. Record the independent sources. |
| B · direct | Original human population, curated atlas marker or spatial observation supports the claim | Use within the documented population. Check whether close alternatives also express it. |
| C · contextual | Shared programme, related population, parent or indirect evidence | Support the broader description. Avoid using this alone to distinguish siblings. |
| D · unresolved | Missing, inconclusive or poorly matched evidence | Withhold as a positive for this claim. Show the missing evidence. |
| X · conflicting | Opposite direction or a demonstrably different population | Keep the discrepancy visible. Exclude that transfer and retain the original label. |

X is a conflict flag. Resolve conflicts by examining the contrast, population and assay before considering replication. A missing row is never a negative. An unreviewed gene has no assigned tier. The initial 22 reviews make no A claims. A direct marker can be shared. Evaluate identity, state, site and function separately. A paper cannot confer confidence in an unseen sample.

For example, report “AT0 marker support B for SFTA2 in HLCA Table 6. Pre-TB secretory is a comparator. Sample assignment unassessed.” Stop at the supported parent if the distinction has no bearing on the question.

## Changes to scoring and translation

- The 22 follow-ups carry marker_evidence tiers. D and X genes are withheld from the affected positive panels. Contextual genes may contribute to a multi-gene programme. They do not independently decide a state. Other panels retain their original status unless specified below.
- State-specific programme variants prevent ANGPTL4, CXCL8 and PRF1 from re-entering the CAF, capillary and NK-like T signatures respectively. Original programmes remain available elsewhere. CYP3A4 stays out of the cluster 3 panel despite broader liver zonation support.
- Removed MERTK and MS4A4A from complement TAM discriminators, MMP14 from hypoxic TAM discriminators and the contextual ductal markers from the progenitor-specific panel. The broader records preserve these associations. The BGC private panel also drops MARCKSL1 and HMGN1.
- AT0 uses SCGB3A2, SFTA2 and shared SFTPB together. Serous uses LTF, LYZ and BPIFB1. TRPM5 replaces HPGDS in tuft discriminators. FOXI2 remains ionocyte context. These are literature-based panel choices pending performance evaluation.
- Positive overlap in the anchor moves PTPRC for antigen-presenting CAF, SELL for gamma-delta T, CD3D and CD3E for adaptive NK, and DCN and KRT17 for basal cells into countermarker_conflicts. Review lineage mixing separately. Other countermarkers remain relative clues. The existing naive/memory subtraction panels are unchanged.
- Eight distinct source labels across seven states move from synonyms to comparators. The Guimaraes spelling is Mono_FCGR3A. Legacy spellings remain searchable. Cycling GC cells no longer imply a dark-zone location. AT0 and pre-TB secretory are separate. Candidate names are searchable without direct scorer translation. Remaining source mappings are crosswalks, never automatic proof of biological equivalence.

## Version selection

A project pin takes precedence through --catalog or BRA_TAXONOMY_JSON. Otherwise BRA uses this bundled edition. For later authorized scoring, pass the lookup's catalog_path to cell_taxonomy.load before calling the scorer. Record the loaded version. Standalone use of the external scorer retains its own default. Existing project results and shared files stay untouched. To reproduce an old analysis, select its original pinned JSON explicitly.

The paper review documents the rationale. No model performance, sensitivity or change in sample labels has been measured for this edition.
