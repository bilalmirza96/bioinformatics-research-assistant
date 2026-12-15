# T cell

[Guide](README.md) · [Source notes](sources.md) · Catalog 0.5.3 · 2026-12-15

Names, functional descriptions, grades, panels, parents and crosswalks reproduce local catalog hypotheses. Neither gene specificity nor exact equivalence has been independently established. Interpretive notes are BRA guidance. Countermarkers may be record-only.

## TCL.CD8.naive_quiescent

**CD8+ naive / stem-memory T cell** · E3 · CL:0000625 · no separate programme recorded

Maintains quiescent lymphoid-homing and TCF7/LEF1-driven stemness reserve prior to antigen priming (Chu 2023).

**Interpretation and nearest alternative**

Compare naive CD8 cells with central memory. Preserve a naive-like designation if prior antigen exposure is unresolved.

**Source review**

Chu 2023 · CD8 Tn (naive) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD8 Tn`. This checks wording only.

**Catalog evidence**

- Panel — CD8A, CCR7, SELL, TCF7, LEF1, IL7R, MAL, S1PR1, SATB1, NELL2, TRABD2A, RCAN3, LTB, FOXP1, PASK, FLT3LG
- Discriminating subset — NELL2, TRABD2A, RCAN3, FOXP1, FLT3LG
- Countermarkers — VIM, DKK3, CLDND1, TRAT1, ANXA1, DUSP2 (stage2_subtract)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD8 Tn (naive), Chu 2023 / CD8 Tn TCF7, Oliveira 2021 / CD8 Naive (TN) cluster 12, Dominguez Conde 2022 / Tcm/Naive cytotoxic T cells, Andreatta 2021 (human) / CD8 naive-like (human), Tooley 2024 (CD8 programmes) / naive/memory programme, Tooley 2024 (CD8 programmes) / decoupled naive/memory programme

## TCL.CD8.central_memory

**CD8+ central memory T cell** · E3 · CL:0000625 · no separate programme recorded

Provides long-lived recirculating antigen-experienced memory capable of rapid secondary clonal expansion.

**Interpretation and nearest alternative**

Compare central memory with naive and precursor exhausted CD8 cells. Receptor specificity needs separate evidence.

**Source review**

Oliveira 2021 · CD8 Memory (TM) cluster 2 · [PMID 34290406](https://pubmed.ncbi.nlm.nih.gov/34290406/)

Melanoma CD8 cells. Antigen specificity was assessed alongside phenotype and cannot be recovered from a name alone.

Exact locator unresolved in retrieved material for `CD8 Memory`. This checks wording only.

**Catalog evidence**

- Panel — IL7R, CCR7, GPR183, S1PR1, TCF7, ANXA1, TRAT1, DUSP2, SARAF, VIM, DKK3, CLDND1
- Discriminating subset — IL7R, CCR7, GPR183, S1PR1, TCF7, TRAT1, DUSP2, SARAF, CLDND1
- Countermarkers — SELL, LEF1, LTB, FOXP1, PASK, FLT3LG (stage2_subtract)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Oliveira 2021 / CD8 Memory (TM) cluster 2, Chu 2023 / CD8 Tcm (central memory)

## TCL.CD8.effector_memory

**CD8+ transitional effector memory T cell** · E3 · CL:0000625 · no separate programme recorded

Represents transitional antigen-experienced CD8+ T cells with inflammatory chemokine release and intermediate granzyme-K effector tone (Andreatta 2021).

**Interpretation and nearest alternative**

Compare effector memory with terminal cytotoxic cells. Do not infer a differentiation trajectory from a reference projection.

**Source review**

Andreatta 2021 (human) · CD8 effector memory (human) · [PMID 34017005](https://pubmed.ncbi.nlm.nih.gov/34017005/)

Reference projection of T-cell states. Check species and reference composition for each transferred label.

Exact locator unresolved in retrieved material for `CD8 effector memory`. This checks wording only.

**Catalog evidence**

- Panel — GZMK, GZMA, CCL5, NKG7, CST7, CXCR4, LMNA, ZFP36L2, CD8A, CD8B, CCR5
- Discriminating subset — NKG7, CXCR4, LMNA, ZFP36L2, CCR5
- Countermarkers — CCR7, SELL, HAVCR2, FOXP3 (record_only)
- Stanford — Lym T CD8+/GZMK+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Andreatta 2021 (human) / CD8 effector memory (human), Chu 2023 / CD8 t-Teff (transitional effector), Chu 2023 / CD8 Teff SEMA4A, Oliveira 2021 / CD8 Effector memory (TEM) cluster 1, Dominguez Conde 2022 / Tem/Trm cytotoxic T cells

## TCL.CD8.cytotoxic_effector

**CD8+ cytotoxic effector / TEMRA T cell** · E3 · CL:0000625 · PRG.cytotoxic_granule

Executes immediate perforin/granzyme target-cell killing with vascular-homing CX3CR1 and S1PR5 expression (Chu 2023).

**Interpretation and nearest alternative**

Compare cytotoxic T cells with NK cells. Establish T lineage separately from the killing programme.

**Source review**

Chu 2023 · CD8 Teff (effector) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD8 Teff`. This checks wording only.

**Catalog evidence**

- Panel — PRF1, GZMB, GZMA, CST7, PLEK, FGFBP2, CX3CR1, S1PR5, KLRG1, ZEB2, ADGRG1, MATK, SAMD3
- Discriminating subset — FGFBP2, CX3CR1, S1PR5, KLRG1, ZEB2, ADGRG1, MATK, SAMD3
- Countermarkers — CCR7, TCF7, CXCL13, FOXP3 (record_only)
- Stanford — Lym T CD8+/GZMB+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD8 Teff (effector), Chu 2023 / CD8 Teff KLRG1, Chu 2023 / CD8 Teff CD244, Dominguez Conde 2022 / Tem/Temra cytotoxic T cells, Tooley 2024 (CD8 programmes) / decoupled effector programme

## TCL.CD8.tissue_resident_memory

**CD8+ tissue-resident memory T cell** · E3 · CL:0000625 · no separate programme recorded

Anchors within epithelial and stromal tissue compartments via integrins ITGAE/ITGA1 for localized tumour immune surveillance.

**Interpretation and nearest alternative**

Compare tissue retention with recent activation. Tissue sampling alone does not demonstrate residency.

**Source review**

Chu 2023 · CD8 Trm (resident memory) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Exact locator unresolved in retrieved material for `CD8 Trm`. This checks wording only.

**Catalog evidence**

- Panel — ITGAE, ITGA1, CXCR6, IL7R, TXNIP, ETS1, PIK3IP1
- Discriminating subset — ITGAE, ITGA1, CXCR6, IL7R, TXNIP, ETS1, PIK3IP1
- Countermarkers — S1PR1, S1PR5, SELL, CCR7 (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD8 Trm (resident memory), Dominguez Conde 2022 / Trm cytotoxic T cells

## TCL.CD8.precursor_exhausted

**CD8+ precursor-exhausted T cell** · E3 · CL:0000625 · no separate programme recorded

Sustains self-renewing TCF7+/SLAMF6+ tumour-reactive CD8+ T-cell pools linked to checkpoint-blockade expansion (Andreatta 2021; Chu 2023).

**Interpretation and nearest alternative**

Compare precursor exhaustion with conventional memory. Retain uncertainty about developmental potential without longitudinal evidence.

**Source review**

Andreatta 2021 (human) · CD8 precursor exhausted (human) · [PMID 34017005](https://pubmed.ncbi.nlm.nih.gov/34017005/)

Reference projection of T-cell states. Check species and reference composition for each transferred label.

Exact locator unresolved in retrieved material for `CD8 precursor exhausted`. This checks wording only.

**Catalog evidence**

- Panel — XCL1, XCL2, CRTAM, PDCD1, LAG3, GZMK, CXCL13
- Discriminating subset — CRTAM, PDCD1, LAG3, CXCL13
- Countermarkers — FGFBP2, CX3CR1, S1PR5, FOXP3 (record_only)
- Stanford — Lym T CD8+/GZMK+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Andreatta 2021 (human) / CD8 precursor exhausted (human), Chu 2023 / CD8 p-Tex (precursor exhausted), Oliveira 2021 / CD8 Progenitor exhausted (TPE) cluster 4

## TCL.CD8.terminal_exhaustion

**CD8+ terminally exhausted T cell** · E3 · CL:0000625 · no separate programme recorded

Reflects chronic tumour-antigen TCR stimulation with high co-inhibitory receptor expression, CXCL13 production, and TOX-driven exhaustion programming (Chu 2023).

**Interpretation and nearest alternative**

Compare terminal exhaustion with recent activation. Functional impairment cannot be established by checkpoint expression alone.

**Source review**

Chu 2023 · CD8 Tex (exhausted) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD8 Tex`. This checks wording only.

**Catalog evidence**

- Panel — CXCL13, HAVCR2, PDCD1, LAG3, ENTPD1, LAYN, TIGIT, TOX, GZMB, PRF1, VCAM1, KRT86, DUSP4
- Discriminating subset — CXCL13, HAVCR2, PDCD1, LAG3, ENTPD1, LAYN, TIGIT, TOX, GZMB, PRF1, VCAM1, KRT86, DUSP4
- Countermarkers — TCF7, CCR7, SELL, FGFBP2 (record_only)
- Stanford — Lym T CD8+/GZMB+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD8 Tex (exhausted), Oliveira 2021 / CD8 Terminally exhausted (TTE) cluster 0, Oliveira 2021 / CD8 Terminally exhausted (TTE) cluster 8, Oliveira 2021 / CD8 Terminally exhausted (TTE) cluster 11, Andreatta 2021 (human) / CD8 terminally exhausted (human), Tooley 2024 (CD8 programmes) / chronic activation programme, Tooley 2024 (CD8 programmes) / decoupled dysfunction programme (72 genes)

## TCL.CD4.naive_quiescent

**CD4+ naive helper T cell** · E3 · CL:0000624 · no separate programme recorded

Circulates through secondary and tertiary lymphoid tissues poised for MHC-II-restricted antigen priming (Andreatta 2021).

**Interpretation and nearest alternative**

Compare naive CD4 with recirculating memory. Preserve the source naive-like qualification.

**Source review**

Andreatta 2021 (human) · CD4 naive-like (human) · [PMID 34017005](https://pubmed.ncbi.nlm.nih.gov/34017005/)

Reference projection of T-cell states. Check species and reference composition for each transferred label.

Exact locator unresolved in retrieved material for `CD4 naive-like`. This checks wording only.

**Catalog evidence**

- Panel — CD4, CD40LG, CCR7, SELL, TCF7, LEF1, IL7R, MAL, S1PR1, FHIT, TCEA3, ANKRD55, TSHZ2, PASK, NOSIP, RIPOR2
- Discriminating subset — FHIT, TCEA3, ANKRD55, TSHZ2, PASK, NOSIP, RIPOR2
- Countermarkers — ANXA1, LMNA, VIM, CXCR4, MYADM, ZFP36 (stage2_subtract)
- Stanford — Lym T CD4+/IL7R+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Andreatta 2021 (human) / CD4 naive-like (human), Chu 2023 / CD4 Tn (naive), Chu 2023 / CD4 Tn FHIT, Chu 2023 / CD4 Tn TCEA3, Chu 2023 / CD4 Tn TCF7 SLC40A1, Chu 2023 / CD4 Tn LEF1 ANKRD55, Dominguez Conde 2022 / Tcm/Naive helper T cells

## TCL.CD4.central_effector_memory

**CD4+ central/effector memory helper T cell** · E3 · CL:0000624 · no separate programme recorded

Sustains antigen-experienced CD4+ helper memory with rapid cytokine recall and tissue trafficking.

**Interpretation and nearest alternative**

The source emphasizes central memory. Keep broader memory when central and effector memory are unresolved.

**Source review**

Chu 2023 · CD4 Tcm (central memory) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD4 Tcm`. This checks wording only.

**Catalog evidence**

- Panel — IL7R, ANXA1, LMNA, KLRB1, GPR183, AQP3, ITGB1, VIM, CXCR4, MYADM, ZFP36
- Discriminating subset — IL7R, ANXA1, LMNA, GPR183, AQP3, ITGB1
- Countermarkers — SELL, LEF1, TCF7, MAL, NOSIP, RIPOR2 (stage2_subtract)
- Stanford — Lym T CD4+/IL7R+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD4 Tcm (central memory), Dominguez Conde 2022 / Tem/Effector helper T cells

## TCL.CD4.th1_effector

**CD4+ Th1 effector helper T cell** · E3 · CL:0000624 · no separate programme recorded

Licenses dendritic cells and macrophages via CD40LG, CXCR3, and type-1 cytokine signalling (Andreatta 2021).

**Interpretation and nearest alternative**

Compare Th1-like helper cells with cytotoxic CD4 cells. Separate interferon response from cytokine secretion.

**Source review**

Andreatta 2021 (human) · CD4 Th1-like (human) · [PMID 34017005](https://pubmed.ncbi.nlm.nih.gov/34017005/)

Reference projection of T-cell states. Check species and reference composition for each transferred label.

Exact locator unresolved in retrieved material for `CD4 Th1-like`. This checks wording only.

**Catalog evidence**

- Panel — TBX21, CXCR3, CD40LG, CCL5, KLRB1, ANXA1, CD4, TNFRSF25
- Discriminating subset — TBX21, CXCR3, ANXA1, TNFRSF25
- Countermarkers — FOXP3, RORC, CXCL13, MKI67 (record_only)
- Stanford — Lym T CD4+/IL7R+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Andreatta 2021 (human) / CD4 Th1-like (human), Dominguez Conde 2022 / Type 1 helper T cells, Dominguez Conde 2022 / Tem/Effector helper T cells PD1+

## TCL.CD4.th17_mucosal

**CD4+ Th17 helper T cell** · E3 · CL:0000624 · no separate programme recorded

Drives type-17 mucosal inflammation and interleukin-17 family cytokine production via RORC, CCR6, IL23R, and IL17A/IL17F/IL22 programmes (Chu 2023).

**Interpretation and nearest alternative**

Compare Th17 with type-17 innate-like T cells. Mucosal residence requires tissue context.

**Source review**

Chu 2023 · Th17 · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `Th17`. This checks wording only.

**Catalog evidence**

- Panel — CCR6, KLRB1, IL17A, IL17F, CCL20, RORA, CXCR6
- Discriminating subset — CCR6, IL17A, IL17F, CCL20, RORA, CXCR6
- Countermarkers — FOXP3, GZMB, TBX21, MKI67 (record_only)
- Stanford — Lym T CD4+/IL7R+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / Th17, Dominguez Conde 2022 / Type 17 helper T cells

## TCL.CD4.follicular_helper

**CD4+ follicular / CXCL13+ helper T cell** · E3 · CL:0002038 · no separate programme recorded

Organizes intratumoral B-cell follicles and germinal-centre maturation via CXCL13, ICOS, CXCR5, and TOX2 programmes (Chu 2023).

**Interpretation and nearest alternative**

Compare follicular with peripheral helper states. Establish follicular location separately from chemokine expression.

**Source review**

Chu 2023 · Tfh (follicular helper) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `Tfh`. This checks wording only.

**Catalog evidence**

- Panel — CXCL13, TOX2, PDCD1, CXCR5, ICOS, CD200, MAF, NMB, TIGIT, ITM2A, SH2D1A
- Discriminating subset — CXCL13, TOX2, PDCD1, CXCR5, ICOS, CD200, MAF, NMB, TIGIT, ITM2A, SH2D1A
- Countermarkers — FOXP3, CCR7, SELL, KLRG1 (record_only)
- Stanford — Lym Tfh CXCL13+ (exact)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / Tfh (follicular helper), Chu 2023 / Tfh c0 (naive-like), Chu 2023 / Tfh c1 (mature), Chu 2023 / Tfh c2 (transitional), Chu 2023 / Tfh c3 (cytotoxic), Chu 2023 / Tfh c4 (IL2RA), Andreatta 2021 (human) / CD4 Tfh (human), Dominguez Conde 2022 / Follicular helper T cells

## TCL.CD4.cytotoxic_effector

**CD4+ cytotoxic effector T cell** · E3 · CL:0000624 · PRG.cytotoxic_granule

Mediates direct MHC class II-restricted cytolysis of target cells through granzyme, perforin, and CCL4/CCL5 release (Chu 2023).

**Interpretation and nearest alternative**

Compare cytotoxic CD4 cells with CD8 contamination and NK-like cells. Verify helper lineage independently.

**Source review**

Chu 2023 · CD4 CTL · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD4 CTL`. This checks wording only.

**Catalog evidence**

- Panel — CD4, GZMA, GZMB, PRF1, CTSW, CCL5, CCL4, HOPX, LGALS1, ALOX5AP, RBPJ
- Discriminating subset — CCL4, HOPX, LGALS1, ALOX5AP, RBPJ
- Countermarkers — FOXP3, CCR7, SELL, CD8A (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD4 CTL, Dominguez Conde 2022 / Memory CD4+ cytotoxic T cells

## TCL.TRG.resting_circulating

**Resting / naive-like regulatory T cell** · E3 · CL:0000815 · no separate programme recorded

Represents quiescent lymphoid-homing FOXP3+ regulatory T cells prior to full intratumoral activation (Chu 2023).

**Interpretation and nearest alternative**

Compare resting regulatory T cells with naive conventional CD4 cells. A quiescent profile cannot prove circulation.

**Source review**

Chu 2023 · Treg c1 (naive-like) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `Treg c1`. This checks wording only.

**Catalog evidence**

- Panel — CCR7, SELL, TCF7, LEF1, KLF2, TXNIP, IKZF4, GIMAP7, ITGB7, GIMAP1, GIMAP4, RASGRP2
- Discriminating subset — KLF2, TXNIP, IKZF4, GIMAP7, ITGB7, GIMAP1, GIMAP4, RASGRP2
- Countermarkers — CCR8, LAYN, GZMB, MKI67 (record_only)
- Stanford — Lym Treg FOXP3+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / Treg c1 (naive-like), Dominguez Conde 2022 / Treg(diff)

## TCL.TRG.activated_resident

**Activated tumour-resident Treg** · E1 · CL:0000815 · no separate programme recorded

Expresses high CTLA4, IL2RA, CCR8, and TNFRSF co-signalling receptors associated with intratumoral regulatory T-cell suppression (Chu 2023; Andreatta 2021).

**Interpretation and nearest alternative**

Compare activated regulatory cells with activated conventional T cells. Suppression and residence need distinct evidence.

**Source review**

Chu 2023 · Treg · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `Treg`. This checks wording only.

**Catalog evidence**

- Panel — FOXP3, IL2RA, CTLA4, TIGIT, TNFRSF4, TNFRSF9, TNFRSF18, CCR8, BATF, IL1R2, LRRC32, ICOS, LAYN
- Discriminating subset — TIGIT, TNFRSF4, TNFRSF9, TNFRSF18, CCR8, BATF, IL1R2, LRRC32, ICOS, LAYN
- Countermarkers — CD8A, GZMB, FGFBP2, SELL (record_only)
- Stanford — Lym Treg FOXP3+ (narrower)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / Treg, Chu 2023 / Treg c0, Chu 2023 / Treg c2 (activated), Chu 2023 / Treg c3 (Th2-like), Chu 2023 / Treg c4 (TNFRSF13B), Chu 2023 / Treg c6 (LRRC32), Andreatta 2021 (human) / Treg (human), Dominguez Conde 2022 / Regulatory T cells, Oliveira 2021 / CD8 Treg-like cluster 9

## TCL.INN.mait_type17

**MAIT innate-like T cell** · E3 · CL:0000940 · no separate programme recorded

Recognizes MR1-presented riboflavin metabolites via TRAV1-2 and mounts RORC/IL18R1-driven type-17 mucosal T-cell cytokine responses (Chu 2023).

**Interpretation and nearest alternative**

Compare MAIT-like cells with conventional type-17 cells. Receptor evidence can resolve uncertain specificity.

**Source review**

Chu 2023 · MAIT · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `MAIT`. This checks wording only.

**Catalog evidence**

- Panel — KLRB1, SLC4A10, TRAV1-2, ZBTB16, NCR3, RORC, CCR6, DPP4, CXCR6, CEBPD
- Discriminating subset — SLC4A10, TRAV1-2, ZBTB16, NCR3, RORC, CCR6, DPP4, CXCR6, CEBPD
- Countermarkers — FOXP3, CCR7, TRDC, CXCL13 (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / MAIT, Chu 2023 / MAIT-like c1, Dominguez Conde 2022 / MAIT cells

## TCL.INN.gamma_delta_cytotoxic

**Gamma-delta cytotoxic T cell** · E3 · CL:0000798 · no separate programme recorded

Mediates MHC-unrestricted stress-ligand surveillance and innate-like effector killing via TCR-gamma/delta receptors (Chu 2023; Oliveira 2021).

**Interpretation and nearest alternative**

Compare gamma-delta with cytotoxic alpha-beta cells. Retain receptor uncertainty where capture is incomplete.

**Source review**

Chu 2023 · Tgd (gamma-delta) c3 · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `Tgd`. This checks wording only.

**Catalog evidence**

- Panel — KLRB1, TRDC, TRGC1, TRDV2, TRGV9, TRGV10, CD300A, FASLG, TNFSF14, ITGAD
- Discriminating subset — TRDC, TRGC1, TRDV2, TRGV9, TRGV10, CD300A, FASLG, TNFSF14, ITGAD
- Countermarkers — CD4, FOXP3, CCR7, SELL (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / Tgd (gamma-delta) c3, Oliveira 2021 / CD8 Gamma-delta-like cluster 10, Dominguez Conde 2022 / gamma-delta T cells, Dominguez Conde 2022 / CRTAM+ gamma-delta T cells

## TCL.INN.nk_like_cytotoxic

**NK-like / KIR+ innate-like T cell** · E3 · CL:0000084 · PRG.cytotoxic_granule

Executes innate-like cytolysis through KIR/KLR activating and inhibitory receptors alongside granzyme/perforin release (Chu 2023).

**Interpretation and nearest alternative**

Compare NK-like T cells with NK doublets. Reserve invariant NKT terminology for appropriate receptor evidence.

**Source review**

Chu 2023 · NKT c0 (FCGR3A GZMB) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `NKT c0`. This checks wording only.

**Catalog evidence**

- Panel — CD7, PRF1, GZMB, CST7, KLRC3, KLRK1, KIR2DL3, KIR2DL1, KIR3DL1, KIR3DL2, FCRL6, KLRC4
- Discriminating subset — KLRC3, KLRK1, KIR2DL3, KIR2DL1, KIR3DL1, KIR3DL2, FCRL6, KLRC4
- Countermarkers — CCR7, TCF7, FOXP3, CXCL13 (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / NKT c0 (FCGR3A GZMB), Chu 2023 / NKT c4, Chu 2023 / CD8 Tsen (senescent-like), Oliveira 2021 / CD8 NK-like cluster 7, Dominguez Conde 2022 / NKT cells

## TCL.PAN.ifn_antiviral

**Interferon-response T cell programme** · E1 · CL:0000084 · PRG.ifn1_response

Orthogonal Level-3 state programme triggered by type-I/II interferon signalling across CD8+, CD4+, and regulatory T cells.

**Interpretation and nearest alternative**

Keep the interferon programme separate from T-cell subtype. The cited population is CD8-restricted.

**Source review**

Chu 2023 · CD8 Tisg (interferon-stimulated genes) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD8 Tisg`. This checks wording only.

**Catalog evidence**

- Panel — ISG15, IFI6, MX1, IFI44L, IFIT1, IFIT3, RSAD2, OAS1, STAT1, ISG20
- Discriminating subset — none recorded
- Countermarkers — MKI67, TOP2A, HSPA6, C1QA (record_only)
- Stanford — Lym T CD8+/ISG15+ (broader)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD8 Tisg (interferon-stimulated genes), Chu 2023 / CD4 Tisg (interferon-stimulated genes), Tooley 2024 (CD8 programmes) / activation/interferon response programme

## TCL.PAN.dissociation_stress

**Dissociation-associated stress T cell** · E1 · CL:0000084 · PRG.dissociation_stress

Orthogonal Level-3 dissociation-associated stress programme integrating heat-shock chaperones and immediate-early AP-1/NR4A factors (Chu 2023; van den Brink 2017).

**Interpretation and nearest alternative**

Compare processing stress with the published tumour stress response. Heat-shock genes alone cannot distinguish those causes.

**Source review**

Chu 2023 · CD8 Tstr (stress response) · [PMID 37248301](https://pubmed.ncbi.nlm.nih.gov/37248301/)

Pan-cancer T cells. Stress, regulatory and proliferative states can overlap conventional T identities.

Text locator found in the retrieved article body for `CD8 Tstr`. This checks wording only.

**Catalog evidence**

- Panel — HSPA1A, HSPA1B, HSPA6, DNAJB1, HSPH1, BAG3, FOS, JUN, NR4A1, ZFP36
- Discriminating subset — none recorded
- Countermarkers — MKI67, TOP2A, CCR7, SELL (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Chu 2023 / CD8 Tstr (stress response), Chu 2023 / CD4 Tstr (stress response), Chu 2023 / Treg c5 (stressed), Oliveira 2021 / CD8 Acutely activated (TAct) cluster 3, Andreatta 2021 (human) / CD8 early activation (human), Tooley 2024 (CD8 programmes) / AP-1/stress response programme

## TCL.PAN.cell_cycle

**Proliferating T cell programme** · E1 · CL:0000084 · PRG.cell_cycle

Orthogonal Level-3 mitotic cell-cycle programme driving clonal expansion across antigen-stimulated CD8+, CD4+, Treg, and gamma-delta T cells.

**Interpretation and nearest alternative**

Keep cycling separate from effector or exhausted identity. Proliferation alone cannot establish tumour reactivity.

**Source review**

Oliveira 2021 · CD8 Proliferating (TProl) cluster 5 · [PMID 34290406](https://pubmed.ncbi.nlm.nih.gov/34290406/)

Melanoma CD8 cells. Antigen specificity was assessed alongside phenotype and cannot be recovered from a name alone.

Exact locator unresolved in retrieved material for `CD8 Proliferating`. This checks wording only.

**Catalog evidence**

- Panel — MKI67, TOP2A, STMN1, UBE2C, BIRC5, NUSAP1, PCNA, CKS1B, ZWINT, CENPF
- Discriminating subset — none recorded
- Countermarkers — CCR7, SELL, KLF2, TXNIP (record_only)
- Stanford — none (none)
- TAM — unmapped (unspecified)
- Published and local aliases — Oliveira 2021 / CD8 Proliferating (TProl) cluster 5, Tooley 2024 (CD8 programmes) / cell cycle programme, Dominguez Conde 2022 / Cycling T cells, Dominguez Conde 2022 / Cycling gamma-delta T cells, Chu 2023 / Proliferative c0 CD8 KLRD1 GZMB CCL4/5, Chu 2023 / Proliferative c1 CD4 CD40LG IL7R, Chu 2023 / Proliferative c2 DNT, Chu 2023 / Proliferative c3 DNT GZMK+, Chu 2023 / Proliferative c4 CD8 C1QBP MT1G/X/E, Chu 2023 / Proliferative c5 CD8 CXCL13 CCL3/4/5 PD-1, Chu 2023 / Proliferative c6 Treg, Chu 2023 / Proliferative c7 CD8 GZMK NKG7 LAG3 PRF1
