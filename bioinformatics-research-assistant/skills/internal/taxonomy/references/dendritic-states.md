# Dendritic

[Guide](README.md) · [Source notes](sources.md) · Catalog 0.5.3 · 2026-12-15

Names, functional descriptions, grades, panels, parents and crosswalks reproduce local catalog hypotheses. Neither gene specificity nor exact equivalence has been independently established. Interpretive notes are BRA guidance. Countermarkers may be record-only.

## DEN.CD1.cross_presenting

**Cross-presenting cDC1** · E1 · CL:0002394 · no separate programme recorded

Cross-presents tumour-derived antigens on MHC class I to prime cytotoxic CD8+ T cells and secretes IL-12/CXCL9.

**Interpretation and nearest alternative**

Compare cDC1 with activated cDC2. Cross-presentation capacity and observed antigen-specific priming are different claims.

**Source review**

Guimaraes 2024 · DC1_CLEC9A · [PMID 38972873](https://pubmed.ncbi.nlm.nih.gov/38972873/)

Pan-cancer myeloid atlas. Figures 2 and 4–5 separate DC subtypes and macrophage programmes. Clinical associations vary with tumour context.

Text locator found in the retrieved article body for `DC1_CLEC9A`. This checks wording only.

**Catalog evidence**

- Panel — CLEC9A, XCR1, CADM1, BATF3, CPNE3, IRF8, WDFY4, RAB7B, IDO1, CLNK, C1orf54, TAP1, SNX3
- Discriminating subset — CPNE3, WDFY4, RAB7B, IDO1, CLNK, C1orf54, TAP1, SNX3
- Countermarkers — CD1C, CLEC10A, LILRA4, C1QA (record_only)
- Stanford — Myl DC cDC1 CLEC9A+ (exact)
- TAM — unmapped (unspecified)
- Published and local aliases — Guimaraes 2024 / DC1_CLEC9A, Zilionis 2019 / hDC1, Maier 2020 / DC1 (human), Salcher 2022 / cDC1, finer scheme: Macrophage and myeloid states (workspace TAM module) / cDC1

## DEN.CD2.classical_mhc2

**Classical antigen-presenting cDC2** · E3 · CL:0002399 · PRG.mhc2_antigen_presentation

Captures extracellular antigens and presents them via MHC class II to prime and polarize CD4+ helper T cells.

**Interpretation and nearest alternative**

Compare conventional cDC2 with DC3 and monocytes. MHC-II expression alone is shared across antigen-presenting cells.

**Source review**

Guimaraes 2024 · DC2_FCER1A · [PMID 38972873](https://pubmed.ncbi.nlm.nih.gov/38972873/)

Pan-cancer myeloid atlas. Figures 2 and 4–5 separate DC subtypes and macrophage programmes. Clinical associations vary with tumour context.

Text locator found in the retrieved article body for `DC2_FCER1A`. This checks wording only.

**Catalog evidence**

- Panel — CD1C, FCER1A, CLEC10A, CD1E, HLA-DQA1, HLA-DQB1, PKIB, CD1B, FCGR2B, CLEC4A, CD33, HLA-DPB1, GPR183, CD1D
- Discriminating subset — PKIB, CD1B, FCGR2B, CLEC4A, CD33, GPR183, CD1D
- Countermarkers — CLEC9A, XCR1, LILRA4, C1QA (record_only)
- Stanford — Myl DC cDC2 CD1C+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Guimaraes 2024 / DC2_FCER1A, Guimaraes 2024 / MonoInter_CLEC10A, Zilionis 2019 / hMonoDC, Maier 2020 / DC2 (human), Salcher 2022 / cDC2, Gonzalez 2022 / cDC2:CD1C+/CLEC10A+, Cheng 2021 (DC tables) / C01_cDC2_CXCR4hi, finer scheme: Macrophage and myeloid states (workspace TAM module) / cDC2

## DEN.CD2.langerhans_mucosal

**Langerhans-like CD1A+ cDC2** · E3 · CL:0002399 · no separate programme recorded

Surveils barrier epithelia via lipid/glycolipid presentation (CD1A) and C-type lectin capture (CD207).

**Interpretation and nearest alternative**

Keep the cDC2 identity explicit. Guimarães Fig. 2c–d distinguishes CD207-positive DC2 from Langerhans cells. Preserve “Langerhans-like” only as resemblance.

**Source review · mapping needs attention**

Guimaraes 2024 · DC2_CD207 · [PMID 38972873](https://pubmed.ncbi.nlm.nih.gov/38972873/) · [PMID 33545035](https://pubmed.ncbi.nlm.nih.gov/33545035/)

Pan-cancer myeloid atlas. Figures 2 and 4–5 separate DC subtypes and macrophage programmes. Clinical associations vary with tumour context.

Text locator found in the retrieved article body for `DC2_CD207`. This checks wording only.

**Catalog evidence**

- Panel — CD1A, CD207, S100B, HLA-DQB2, FCER1A, CLDN1, LTB, ALOX5AP, CD1C, PTGS1
- Discriminating subset — CD1A, CD207, S100B, HLA-DQB2, CLDN1, LTB, ALOX5AP, PTGS1
- Countermarkers — CLEC9A, LILRA4, C1QA, FCN1 (record_only)
- Stanford — Myl DC cDC2 CD1C+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Guimaraes 2024 / DC2_CD207, Zilionis 2019 / hDC2, Cheng 2021 (DC tables) / C02_cDC2_CD1A

## DEN.CD2.inflammatory_cytokine

**Inflammatory NF-kB cDC2** · E3 · CL:0002399 · PRG.nfkb_inflammatory

Activates NF-kB-driven pro-inflammatory cytokine (IL1B) and EGFR-ligand (AREG/HBEGF) signalling within inflamed tumours (Cheng 2021).

**Interpretation and nearest alternative**

Compare cytokine-rich cDC2 with inflammatory monocytes. Test whether the identity remains interpretable outside the inflammatory programme.

**Source review**

Cheng 2021 (DC tables) · C03_cDC2_IL1B · [PMID 33545035](https://pubmed.ncbi.nlm.nih.gov/33545035/)

Pan-cancer infiltrating myeloid populations. Compare DC and mast states across cancers.

Exact locator unresolved in retrieved material for `C03_cDC2_IL1B`. Only abstract-level review available. This checks wording only.

**Catalog evidence**

- Panel — IL1B, NFKBIA, NFKBIZ, TNFAIP3, AREG, HBEGF, ICAM1, NR4A3, BCL2A1, PLAUR, CXCL8, MAP3K8
- Discriminating subset — AREG, HBEGF, ICAM1, NR4A3, BCL2A1, PLAUR, MAP3K8
- Countermarkers — CLEC9A, LILRA4, LAMP3, C1QA (record_only)
- Stanford — Myl DC cDC2 CD1C+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Cheng 2021 (DC tables) / C03_cDC2_IL1B, Guimaraes 2024 / DC2_AREG, Guimaraes 2024 / DC_CXCL8

## DEN.CD2.ifn_activated

**Interferon-activated cDC2** · E3 · CL:0002399 · PRG.ifn1_response

Upregulates type-I interferon antiviral and ISG activation programmes to enhance dendritic co-stimulation in tumours (Cheng 2021).

**Interpretation and nearest alternative**

Compare interferon-responsive cDC2 with pDCs. A response to interferon cannot identify its producer.

**Source review**

Cheng 2021 (DC tables) · C05_cDC2_ISG15 · [PMID 33545035](https://pubmed.ncbi.nlm.nih.gov/33545035/)

Pan-cancer infiltrating myeloid populations. Compare DC and mast states across cancers.

Exact locator unresolved in retrieved material for `C05_cDC2_ISG15`. Only abstract-level review available. This checks wording only.

**Catalog evidence**

- Panel — ISG15, IFI6, MX1, IFIT1, IFIT3, IFI44L, IFITM3, LY6E, IFI35, EPSTI1, PARP9, UBE2L6, TRIM22, IFI44
- Discriminating subset — IFITM3, LY6E, IFI35, EPSTI1, PARP9, UBE2L6, TRIM22, IFI44
- Countermarkers — CLEC9A, LILRA4, C1QA, FABP4 (record_only)
- Stanford — Myl DC cDC2 CD1C+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Cheng 2021 (DC tables) / C05_cDC2_ISG15, Cheng 2021 (DC tables) / C06_cDC2_CXCL9

## DEN.DC3.monocyte_like_inflammatory

**Monocyte-like inflammatory DC3** · E3 · CL:0002399 · no separate programme recorded

Combines inflammatory C-type lectin and innate-sensing features with CD1c+ dendritic antigen presentation in inflamed tissues (Guimaraes 2024).

**Interpretation and nearest alternative**

Compare DC3 with monocytes and cDC2. Avoid a lineage-origin claim based on a monocyte-like signature.

**Source review**

Guimaraes 2024 · DC3_CD14 · [PMID 38972873](https://pubmed.ncbi.nlm.nih.gov/38972873/)

Pan-cancer myeloid atlas. Figures 2 and 4–5 separate DC subtypes and macrophage programmes. Clinical associations vary with tumour context.

Text locator found in the retrieved article body for `DC3_CD14`. This checks wording only.

**Catalog evidence**

- Panel — CTSS, SYK, IFI30, IL10RA, CD44, EREG, SERPINB6, SH3KBP1, VCAN
- Discriminating subset — SYK, IFI30, IL10RA, CD44, EREG, SERPINB6, SH3KBP1, VCAN
- Countermarkers — CLEC9A, LILRA4, LAMP3, CCR7 (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Guimaraes 2024 / DC3_CD14, Cheng 2021 (DC tables) / C04_cDC2_FCN1

## DEN.MRG.immunoregulatory_migratory

**Mature immunoregulatory mregDC** · E1 · CL:0000841 · no separate programme recorded

Executes a conserved DC maturation, CCR7-dependent lymph-node migration, and PD-L1/IDO1/CCL19 immunoregulatory programme (Maier 2020).

**Interpretation and nearest alternative**

Preserve maturation as an overlay on DC identity. Compare mature DC1 and DC2 programmes before inferring a separate lineage or migration.

**Source review**

Maier 2020 · mregDC (human) · [PMID 32269339](https://pubmed.ncbi.nlm.nih.gov/32269339/)

Lung cancer DC maturation. Regulatory features can accompany maturation across conventional DC origins.

Text locator found in the retrieved article body for `mregDC`. This checks wording only.

**Catalog evidence**

- Panel — LAMP3, FSCN1, CCL22, LAD1, BIRC3, CD274, CCR7, CCL19, PDCD1LG2, CD83, IL4I1, EBI3, CSF2RA, IDO1
- Discriminating subset — CCR7, CCL19, PDCD1LG2, CD83, IL4I1, EBI3, CSF2RA, IDO1
- Countermarkers — CLEC9A, CD1C, LILRA4, C1QA (record_only)
- Stanford — Myl DC mregDC LAMP3+ (exact)
- TAM — unmapped (unspecified)
- Published and local aliases — Maier 2020 / mregDC (human), Cheng 2021 (DC tables) / mregDC_LAMP3, Cheng 2021 (DC tables) / Migratory_DC, Zilionis 2019 / hDC3, Guimaraes 2024 / DC_LAMP3, Salcher 2022 / DC mature, finer scheme: Macrophage and myeloid states (workspace TAM module) / mregDC_LAMP3

## DEN.PDC.type1_ifn_producing

**Plasmacytoid dendritic cell** · E3 · CL:0000784 · no separate programme recorded

Detects nucleic acids via TLR7/9 to produce massive bursts of type-I interferons and modulate intratumoral innate sensing.

**Interpretation and nearest alternative**

Compare pDC identity with interferon-stimulated conventional DCs. Production requires evidence beyond interferon response.

**Source review**

Guimaraes 2024 · pDC · [PMID 38972873](https://pubmed.ncbi.nlm.nih.gov/38972873/)

Pan-cancer myeloid atlas. Figures 2 and 4–5 separate DC subtypes and macrophage programmes. Clinical associations vary with tumour context.

Text locator found in the retrieved article body for `pDC`. This checks wording only.

**Catalog evidence**

- Panel — LILRA4, CLEC4C, IL3RA, TCF4, IRF7, PLD4, TLR7, IRF8, SLC15A4, BCL11A, SPIB, GZMB, CD2AP, LAMP5
- Discriminating subset — TLR7, SLC15A4, BCL11A, SPIB, GZMB, CD2AP, LAMP5
- Countermarkers — CLEC9A, CD1C, C1QA, CD3D (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Guimaraes 2024 / pDC, Zilionis 2019 / hpDC, Salcher 2022 / pDC, finer scheme: Macrophage and myeloid states (workspace TAM module) / pDC
