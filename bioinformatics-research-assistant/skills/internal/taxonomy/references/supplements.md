# Original tables and atlas cross-checks

Catalog 0.5.3 · 15 December 2026 · all 121 states. These notes supersede the open questions in [the first review](review.md). They change guidance only. The source dictionary, grades and scoring remain frozen.

## How to use the evidence

Prefer human studies with matching tissue, disease, assay and population. Use independent replication and spatial, protein or functional validation for the claim they actually test. Keep a discrepancy visible even when a larger atlas supports the broader biology. Journal prestige and repository membership carry no independent weight.

Start with the [HCA organization](https://github.com/humancellatlas) for provenance. Use the [HLCA authors' repository](https://github.com/LungCellAtlas/HLCA_reproducibility) and [published workbook](https://pubmed.ncbi.nlm.nih.gov/37291214/) for lung labels and contrasts. For immune cells use the [cross-tissue atlas](https://pubmed.ncbi.nlm.nih.gov/35549406/) and [CellTypist encyclopedia](https://github.com/Teichlab/celltypist_wiki). Check [HPA v26](https://www.proteinatlas.org/about/download) proteinatlas.tsv columns 20 and 23 for specificity and population names. The release differs from the original Karlsson paper. Atlas reuse of source cohorts is possible. Count a paper, its repository and its supplement as one source.

**Names.** Each row retains a catalog name and source. A table locator verifies the displayed source string or numbered column only. Descriptive expansions remain interpretations. Use the matching lineage review for relationship and tissue. A comparator is never an interchangeable name. Local names have no paper claim. A gap leaves the existing article evidence intact.

**Countermarkers.** Every proposed negative starts unresolved as an exclusion. Signed entries give the published effect and adjusted P (rounded, zero as printed), with one-based row. A negative effect supports relative depletion only in that comparison. A positive effect flags potential overlap, including weak results. Read adjusted P before drawing conclusions. List membership, atlas enrichment elsewhere and omission from a truncated list cannot establish absence. Unlisted genes have no directional evidence here. No universal veto or new threshold follows.

**Source key.** Row numbers include headers. Unless a special sheet is named, use the cluster printed on the corresponding row.

- Coulton Data 4 short.label and Data 6 cluster number. Guimaraes Data 5 uses merged labels. Chu uses the named S table. Rebuffet separates the three- and six-cluster sheets. Qian Table S5 separates lineage sheets.
- Zilionis Table S2 DGE_results records enrichment over the next population, with FDR. Salcher S5 and Dominguez Conde v2 Basic celltype information are curated lists. Cheng S2 and S4B, Maier S2 human rows, Andreatta Human signatures and Tooley S1 are gene lists.
- Cords Dataset 3 is MOESM6. Luo Data 2 uses numbered columns. Elyada S13 gives avgDiff. Korsunsky S8 uses Marginal rows and reports nominal P. Gonzalez S2 uses Stromal Markers. Oliveira S4 uses five-column blocks. Netskar uses the author file nhood_markers_all.csv group-specific logFC and adj.P.Val.
- Garcia MOESM3 distinguishes ex vivo from post mortem. Yang MOESM6 compares within compartment. Winkler uses the authors’ marker TSVs. MacParland MOESM4 and Travaglini MOESM6 use numbered worksheets. HLCA Table 5 gives finest labels and Table 6 gives marker level and reference. Parent markers apply only at that level. HLCA lung labels outside the lung are comparisons only.

## FIB.ACT.ecm_remodelling

Matrix-remodelling CAF

**Countermarkers under review** — PI16, CD34, RGS5, PTPRC. No unconditional exclusion.

- **mCAF (matrix CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · mCAF · Dataset 3 r2
- **CAFinfla (c2, inflammatory CAF)** · [Luo 2022](https://pubmed.ncbi.nlm.nih.gov/36333338/) · candidate · c2 · Data 2 r3
- **C10_COMP (CAF)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C10_COMP · Fibroblast r362
- **C11_SERPINE1 (CAF)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C11_SERPINE1 · Fibroblast r402
- **C4 SPARC+COL3A1+** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · SPARC+COL3A1+ C4 · S8 r9

## FIB.ACT.contractile_myofibroblast

Contractile myofibroblast CAF

**Countermarkers under review** — PI16, CFD, MYH11, RGS5. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r38 Myofibroblasts · T6 countermarker overlap CFD r8 (Fibroblast lineage vs Stroma)
- **myCAF (human)** · [Elyada 2019](https://pubmed.ncbi.nlm.nih.gov/31197017/) · anchor · myCAF · S13 r1
- **CAFmyo (c1, myofibroblast CAF)** · [Luo 2022](https://pubmed.ncbi.nlm.nih.gov/36333338/) · candidate · c1 · Data 2 r3 — MYH11 r12 +3.116, adj P 0 / RGS5 r3 +4.928, adj P 0
- **vCAF (vascular CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · candidate · vCAF · Dataset 3 r967 — MYH11 r967 +3.115, adj P 0
- **C7_MYH11 (myofibroblasts)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C7_MYH11 · Fibroblast r242 — MYH11 r242 +2.268, adj P 0
- **C13 MYH11+** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · MYH11+ C13 · S8 r8 — MYH11 r8 +1.694 / RGS5 r670 +0.8402

## FIB.RES.universal_adventitial

Universal adventitial fibroblast

**Countermarkers under review** — MMP11, POSTN, LRRC15, ACTA2. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r34 Adventitial fibroblasts · T6 DCN r4 (Stroma vs Full atlas), MFAP4 r5 (Stroma vs Full atlas), LUM r6 (Fibroblast lineage vs Stroma), CFD r8 (Fibroblast lineage vs Stroma), MFAP5 r9 (Adventitial fibroblasts vs Fibroblast lineage), PI16 r11 (Adventitial fibroblasts vs Fibroblast lineage)
- **C9_CFD (adipogenic fibroblasts)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C9_CFD · Fibroblast r322
- **CAFadi (c4, adipogenic CAF)** · [Luo 2022](https://pubmed.ncbi.nlm.nih.gov/36333338/) · candidate · c4 · Data 2 r3
- **NF (c3, normal fibroblast)** · [Luo 2022](https://pubmed.ncbi.nlm.nih.gov/36333338/) · candidate · c3 · Data 2 r3
- **NF (c5, normal fibroblast)** · [Luo 2022](https://pubmed.ncbi.nlm.nih.gov/36333338/) · candidate · c5 · Data 2 r3
- **C5 FBLN1+** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · FBLN1+ C5 · S8 r35
- **C9 CD34+MFAP5+** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · CD34+MFAP5+ C9 · S8 r3
- **C1_KCNN3 (fibroblast-like, colon-specific)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C1_KCNN3 · Fibroblast r2

## FIB.ACT.inflammatory_cytokine

Inflammatory cytokine CAF

**Countermarkers under review** — ACTA2, MYH11, RGS5, MKI67. No unconditional exclusion.

- **iCAF (human)** · [Elyada 2019](https://pubmed.ncbi.nlm.nih.gov/31197017/) · anchor · iCAF · S13 r1
- **iCAF (inflammatory CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · candidate · iCAF · Dataset 3 r496
- **C8 PTGS2+SEMA4A+** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · PTGS2+SEMA4A+ C8 · S8 r20
- **C12** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · C12 · S8 r155

## FIB.MUC.epithelial_niche@col

Mucosal epithelial-niche fibroblast

**Countermarkers under review** — PI16, CD34, MYH11, RGS5. No unconditional exclusion.

- **C2_ADAMDEC1 (colon lamina propria fibroblasts)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C2_ADAMDEC1 · Fibroblast r42
- **C3_SOX6 (colon crypt niche fibroblasts)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C3_SOX6 · Fibroblast r82
- **C3** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · C3 · S8 r98

## FIB.ACT.ifn_response

Interferon-response CAF

**Countermarkers under review** — PI16, MYH11, MKI67, RGS5. No unconditional exclusion.

- **ifnCAF (interferon-response CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · ifnCAF · Dataset 3 r2672
- **C11 CXCL10+CCL19+** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · CXCL10+CCL19+ C11 · S8 r2

## FIB.ACT.lymphoid_reticular

Lymphoid-organizing reticular CAF

**Countermarkers under review** — COL10A1, LRRC15, MYH11, MKI67. No unconditional exclusion.

- **rCAF (reticular-like CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · rCAF · Dataset 3 r3309

## FIB.ACT.antigen_presenting

Antigen-presenting CAF

**Countermarkers under review** — CD80, CD86, PTPRC, RGS5. No unconditional exclusion.

- **apCAF (antigen-presenting CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · apCAF · Dataset 3 r3246 — PTPRC r3260 +0.7549, adj P 3.53e-151

## FIB.ACT.hypoxic_glycolytic

Hypoxic glycolytic CAF

**Positive marker follow-up**

Inconclusive. Cords Supplementary Dataset 3 (MOESM6), tCAF row 2456 reports ANGPTL4 at +0.530 log2 fold change with adjusted P = 0.844. Compare iCAF row 962 and vCAF row 1486. HK2 lacks a matching tCAF row. Keep both provisional. The expansion of tCAF is tumour-like, which does not establish hypoxia.

**Countermarkers under review** — PI16, CD34, MYH11, CD74. No unconditional exclusion.

- **tCAF (tumour-like CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · tCAF · Dataset 3 r2124

## FIB.ACT.dissociation_stress

Dissociation-associated stress CAF

**Countermarkers under review** — PI16, MKI67, TOP2A, CD74. No unconditional exclusion.

- **hsp_tCAF** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · hsp_tCAF · Dataset 3 r2457
- **C2** · [Korsunsky 2022](https://pubmed.ncbi.nlm.nih.gov/35649411/) · candidate · C2 · S8 r591

## FIB.PAN.cell_cycle

Proliferating CAF

**Countermarkers under review** — PI16, CD34, PTPRC, PECAM1. No unconditional exclusion.

- **dCAF (dividing CAF)** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · anchor · dCAF · Dataset 3 r3614

## FIB.HSC.hepatic_stellate@liv

Hepatic stellate cell

**Countermarkers under review** — PTPRC, PECAM1, ALB, KRT19. No unconditional exclusion.

- **Cluster 20 hepatic stellate cells** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 20 · MOESM4 r1 — PTPRC r1998 -1.713, adj P 0.4583
- **hepatic stellate cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Hepatic stellate cells in DCN specificity record. Label check only.

## FIB.MES.serosal_mesothelium@ser

Mesothelial cell

**Countermarkers under review** — PTPRC, PECAM1, EPCAM, RGS5. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r42 Mesothelium · T6 UPK3B r7 (Mesothelium vs Stroma), ITLN1 r8 (Mesothelium vs Stroma)
- **C6_CALB2 (mesothelium-derived)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C6_CALB2 · Fibroblast r202
- **mesothelial cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Mesothelial cells in HAS1 specificity record. Label check only.

## FIB.BMS.marrow_hematopoietic_niche@bon

CXCL12+ bone-marrow stromal niche cell

**Countermarkers under review** — PTPRC, PECAM1, EPCAM, BGLAP. No unconditional exclusion.

- **Adipo-MSC** · [Bandyopadhyay 2024](https://pubmed.ncbi.nlm.nih.gov/38714197/) · anchor · Marrow atlas, Figs. 2 and S3. Keep progenitors separate from differentiated osteoblasts.
- **MSC1** · [de Jong 2021](https://pubmed.ncbi.nlm.nih.gov/34017122/) · candidate · Gap — original table label unconfirmed. Retain source wording.
- **bone marrow mscs** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Bone marrow MSCs in EPYC specificity record. Label check only.

## MUR.PER.vascular_stabilization

Homeostatic capillary pericyte

**Countermarkers under review** — MYH11, PECAM1, PTPRC, COL1A1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r36 Pericytes · T6 no shared panel entry
- **PC (pericytes)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · anchor · PC · amperi_markers_PC.tsv r2
- **Pericyte 2 (Per2)** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · candidate · Per2 · ex vivo r1313 · post mortem r5110
- **Pericyte 1** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · Pericyte 1 · Mural r3
- **Pericyte 2** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · Pericyte 2 · Mural r137

## MUR.PER.angiogenic_remodelling

Angiogenic basement-membrane pericyte

**Countermarkers under review** — MYH11, PECAM1, PTPRC, CD74. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r36 Pericytes · T6 no shared panel entry
- **C8_RGS5 (pericytes)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C8_RGS5 · Fibroblast r282
- **Pericytes** · [Cords 2023](https://pubmed.ncbi.nlm.nih.gov/37463917/) · candidate · Pericyte · Dataset 3 r1500
- **Pericyte 1 (Per1)** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · candidate · Per1 · ex vivo r2458 · post mortem r4471
- **CAFEndMT (c6, endothelial-mesenchymal CAF)** · [Luo 2022](https://pubmed.ncbi.nlm.nih.gov/36333338/) · candidate · c6 · Data 2 r3

## MUR.VSM.contractile_arteriolar

Contractile vascular smooth muscle

**Countermarkers under review** — PECAM1, PTPRC, CD163, COL1A1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r39 Smooth muscle · T6 MYH11 r6 (Smooth muscle vs Stroma), PLN r8 (Smooth muscle vs Stroma)
- **aSMC** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · anchor · aSMC · ex vivo r1610 · post mortem r645
- **aSMC** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · Fig. 3a–b separates aSMC and aaSMC. The mural sheet uses SMC and aaSMC.
- **aaSMC** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · aaSMC · Mural r412
- **SMC (smooth muscle cells)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · SMC · amperi_markers_SMC.tsv r2

## MUR.FBM.synthetic_remodelling

Synthetic fibromyocyte

**Countermarkers under review** — PECAM1, PTPRC, CD74, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r39 Smooth muscle · T6 no shared panel entry
- **FBMC (fibromyocytes)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · anchor · FBMC · amperi_markers_FBMC.tsv r2

## END.ANG.sprouting_tip

Angiogenic tip endothelial cell

**Countermarkers under review** — ACKR1, PROX1, GJA5, PTPRC. No unconditional exclusion.

- **C1_ESM1 (tip)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C1_ESM1 · Endothelial r2

## END.CAP.fenestrated_tumour

Fenestrated tumour capillary EC

**Countermarkers under review** — CA4, PROX1, GJA5, ACKR1. No unconditional exclusion.

- **C3_TEC (capillary subcluster)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C3_TEC · capillary EC r145

## END.ART.vasoregulatory

Arterial vasoregulatory EC

**Countermarkers under review** — ACKR1, PROX1, ESM1, PTPRC. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r25 EC arterial · T6 DKK2 r6 (EC arterial vs Endothelial), IGFBP3 r7 (EC arterial vs Endothelial)
- **C4_FBLN5 (arterial)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C4_FBLN5 · Endothelial r122
- **Arteriole EC** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · candidate · aEndo · ex vivo r2 · post mortem r2
- **Arterial BEC** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · Arterial · BECs r199
- **Art1 (arterial 1)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Art1 · endothelial_markers_Art1.tsv r2
- **Art2 (arterial 2)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Art2 · endothelial_markers_Art2.tsv r2
- **Art3 (arterial 3)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Art3 · endothelial_markers_Art3.tsv r2

## END.CAP.homeostatic_exchange

Homeostatic capillary exchange EC

**Countermarkers under review** — ESM1, ACKR1, PROX1, GJA5. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r27 EC general capillary · T6 FCN3 r10 (EC general capillary vs Blood vessels)
- **C3_CA4 (capillary)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C3_CA4 · Endothelial r82
- **C3_NEC1 (capillary subcluster)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C3_NEC1 · capillary EC r2
- **C3_NEC2 (capillary subcluster)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C3_NEC2 · capillary EC r42
- **Capillary EC** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · candidate · capEndo · ex vivo r388 · post mortem r1238
- **Capillary BEC** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · Capillary · BECs r3
- **Cap (capillary)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Cap · endothelial_markers_Cap.tsv r2

## END.CAP.lipid_transport

Lipid-transport capillary EC

**Countermarkers under review** — ACKR1, PROX1, GJA5, ESM1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r26 EC aerocyte capillary · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r27 EC general capillary · T6 no shared panel entry
- **C3_NEC4 (capillary subcluster)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C3_NEC4 · capillary EC r105

## END.CAP.inflammatory_cytokine

Inflammatory capillary EC

**Positive marker follow-up**

Unresolved. Qian Table S5 capillary EC, C3_NEC3 top 40, lists none of CXCL8, PTGS2 or CXCL1. Figure S2h supports the inflammatory context via IL6, CCL2 and ICAM1. Retain a broader inflammatory capillary description. The [human lung endothelial atlas](https://pmc.ncbi.nlm.nih.gov/articles/PMC8300155/) distinguishes aerocytes and general capillaries. Preserve this identity axis separately from inflammatory activation.

**Countermarkers under review** — PROX1, GJA5, ESM1, PTPRC. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r26 EC aerocyte capillary · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r27 EC general capillary · T6 no shared panel entry
- **C3_NEC3 (capillary subcluster)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C3_NEC3 · capillary EC r65

## END.VEN.leukocyte_recruiting

Venous / HEV leukocyte-recruiting EC

**Countermarkers under review** — GJA5, PROX1, ESM1, CA4. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r28 EC venous systemic · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r29 EC venous pulmonary · T6 no shared panel entry
- **C2_ACKR1 (HEV and venous)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C2_ACKR1 · Endothelial r42
- **Venule EC** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · candidate · vEndo · ex vivo r796 · post mortem r5890
- **Venous BEC** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · candidate · Venous · BECs r78
- **Venous (vein)** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Venous · endothelial_markers_Venous.tsv r2
- **Venule** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Venule · endothelial_markers_Venule.tsv r2 — CA4 r39 +1.498, adj P 0
- **Cluster 13 endothelial (non-LSEC; central vein and portal vessels)** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · candidate · Cluster 13 · MOESM4 r1 — PROX1 r1678 -1.174, adj P 3.178e-14

## END.LYM.lymphatic_drainage

Lymphatic endothelial cell

**Countermarkers under review** — ACKR1, GJA5, ESM1, VWF. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r30 Lymphatic EC mature · T6 CCL21 r6 (Lymphatic EC vs Endothelial), TFF3 r7 (Lymphatic EC vs Endothelial), MMRN1 r8 (Lymphatic EC vs Endothelial), LYVE1 r9 (Lymphatic EC mature (manually added) vs Lymphatic EC), CCL21 r10 (Lymphatic EC mature (manually added) vs Lymphatic EC)
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r31 Lymphatic EC proliferating · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r32 Lymphatic EC differentiating · T6 CCL21 r6 (Lymphatic EC vs Endothelial), TFF3 r7 (Lymphatic EC vs Endothelial), MMRN1 r8 (Lymphatic EC vs Endothelial), PROX1 r9 (Lymphatic EC differentiating (manually added) vs Lymphatic EC)
- **C5_PROX1 (lymphatic)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C5_PROX1 · Endothelial r162

## END.SIN.hepatic_scavenger@liv

Hepatic sinusoidal scavenger EC

**Countermarkers under review** — PROX1, GJA5, ESM1, PTPRC. No unconditional exclusion.

- **Cluster 12 endothelial (central venous LSEC)** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 12 · MOESM4 r1 — PROX1 r1324 -1.175, adj P 3.467e-21 / PTPRC r1704 -1.681, adj P 3.428e-22
- **Cluster 11 endothelial (periportal LSEC)** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · candidate · Cluster 11 · MOESM4 r1 — PROX1 r1477 -1.162, adj P 3.714e-19 / GJA5 r104 +0.4689, adj P 8.545e-87 / PTPRC r1842 -1.668, adj P 6.08e-23

## END.PAN.dissociation_stress

Dissociation-associated stress endothelial cell

**Countermarkers under review** — ESM1, PROX1, GJA5, PTPRC. No unconditional exclusion.

- **Tip-like BEC cluster** · [Yang AC 2022](https://pubmed.ncbi.nlm.nih.gov/35165441/) · anchor · Tip-like/ Proteostatic · BECs r281

## MYL.RTM.alveolar_surfactant@lng

Alveolar macrophage

**Countermarkers under review** — FCN1, S100A8, SPP1, CD3D. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r54 Alveolar macrophages · T6 MARCO r10 (Alveolar macrophages (poss. lowly expressed, non-unique) vs Myeloid), FABP4 r11 (Alveolar macrophages (poss. lowly expressed, non-unique) vs Myeloid)
- **0 (alveolar macrophages)** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 0_AlvMac · Data 4 r3 · Data 6 r3 — SPP1 r3 -5.162, adj P 0
- **Mac_Alv-like** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_Alv-like · Macrophages r4
- **hMac7** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac7 · Fig. 5B r1565
- **Macrophage (alveolar)** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · Macrophage alveolar · S5 r529

## MYL.RTM.perivascular_interstitial

Perivascular interstitial RTM

**Countermarkers under review** — SPP1, FCN1, S100A8, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r59 Interstitial Mph perivascular · T6 F13A1 r9 (Interstitial Mph perivascular vs Myeloid), FOLR2 r10 (Interstitial Mph perivascular vs Myeloid)
- **RTM_Int** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · RTM_Int · Macrophages r244
- **RTM-like_MT** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · RTM-like_MT · Macrophages r334 — FCN1 r342 +0.9734, adj P 1.73e-140 / S100A8 r345 +1.231, adj P 1.3e-117
- **1_MetM2Mac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 1_MetM2Mac · Data 4 r23 · Data 6 r1109 — SPP1 r1110 -3.021, adj P 0 / S100A8 r1119 -1.508, adj P 0
- **hMac6** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac6 · Fig. 5B r1415
- **hMac8** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac8 · Fig. 5B r1798
- **Macrophage** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · Macrophage · S5 r490 — SPP1 r525 listed

## MYL.RTM.heme_iron_recycling

Heme-metabolizing iron-recycling macrophage

**Countermarkers under review** — FCN1, CXCL9, ISG15, MKI67. No unconditional exclusion.

- **21_HemeMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 21_HemeMac · Data 4 r448 · Data 6 r11350 — ISG15 r11384 -0.9699, adj P 2.83e-29

## MYL.KUP.hepatic_scavenger@liv

Kupffer cell

**Countermarkers under review** — FCN1, S100A12, CD3D, MS4A1. No unconditional exclusion.

- **Cluster 10 non-inflammatory macrophages (Kupffer cells)** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 10 · MOESM4 r1 — CD3D r1956 -1.361, adj P 3.954e-10
- **kupffer cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Kupffer cells in MARCO specificity record. Label check only.

## MYL.MGL.cns_homeostatic@cns

Microglia

**Countermarkers under review** — CD163, MRC1, CD3D, MS4A1. No unconditional exclusion.

- **Microglia** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · anchor · MOESM6 Microglia C4 DEGs is subset-specific. Homeostasis remains unresolved.
- **Microglia** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Fig. 4F–G distinguishes IBA1+P2RY12− macrophages from IBA1+P2RY12+ microglia. The protein contrast is context specific.
- **microglia** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Microglia in PRDM11 specificity record. Label check only.

## MYL.BAM.cns_border_macrophage@cns

CNS border-associated macrophage

**Countermarkers under review** — P2RY12, TMEM119, CD3D, MS4A1. No unconditional exclusion.

- **PVM_CD163 (brain perivascular macrophage)** · [Lee 2026](https://pubmed.ncbi.nlm.nih.gov/42581323/) · anchor · A related [brain study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11643149/) names a CD163 cluster with F13A1. Preserve PVM_CD163 as a descriptive alias pending table confirmation.
- **Perivascular macrophage** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · candidate · Gap — original table label unconfirmed. Retain source wording.
- **Macrophage** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Fig. 4F–G distinguishes IBA1+P2RY12− macrophages from IBA1+P2RY12+ microglia. The protein contrast is context specific.

## MYL.MDM.complement_phagocytic

Complement-phagocytic C1Q+ TAM

**Positive marker follow-up**

Related macrophages only. Neither MERTK nor MS4A4A has a Coulton Data 6 cluster 2 row. Zilionis Table S2 Fig. 5B places MERTK in hMac8 (1865) and MS4A4A in hMac6 (1502). Guimaraes Data 5 broad row 64 is mononuclear phagocytes. Keep the C3Mac to C1QC_TAM crosswalk provisional.

[PMID 30979687](https://pubmed.ncbi.nlm.nih.gov/30979687/)

**Countermarkers under review** — SPP1, FCN1, S100A8, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r58 Monocyte-derived Mph · T6 countermarker overlap SPP1 r9 (Monocyte-derived Mph (poss. lowly expressed, non-unique, non-universal) vs Myeloid)
- **C1QC_TAM** · local crosswalk only
- **2_C3Mac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 2_C3Mac · Data 4 r45 · Data 6 r1535 — S100A8 r1536 -2.142, adj P 0
- **Mac_AgPres** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_AgPres · Macrophages r214
- **MAMs:APOE+** · [Gonzalez 2022](https://pubmed.ncbi.nlm.nih.gov/35063085/) · candidate · MAMs:APOE+ · S2 r363 — SPP1 r368 +3.825, adj P 0

## MYL.MDM.hypoxic_angiogenic~spp1_hi

Hypoxic angiogenic SPP1+ TAM

**Positive marker follow-up**

Other clusters. Coulton Data 6 reports MMP14 in 3_ICIMac1 (2283) and 16_ECMHomeoMac (8151). Guimaraes Data 5 Mac_Hypo and Mac_Angio provide no matching MMP14 row. Do not use it to distinguish SPP1-high cells.

**Countermarkers under review** — CXCL9, CXCL10, FOLR2, LYVE1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r58 Monocyte-derived Mph · T6 SPP1 r9 (Monocyte-derived Mph (poss. lowly expressed, non-unique, non-universal) vs Myeloid)
- **SPP1_TAM** · local crosswalk only
- **Mac_Hypo** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · Mac_Hypo · Macrophages r64
- **Mac_Angio** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_Angio · Macrophages r34
- **3_ICIMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 3_ICIMac1 · Data 4 r66 · Data 6 r2076
- **16_ECMHomeoMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 16_ECMHomeoMac · Data 4 r342 · Data 6 r7933 — FOLR2 r7973 -0.9186, adj P 2.797e-249
- **hMac1** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac1 · Fig. 5B r826

## MYL.MDM.lipid_handling

Lipid-associated TREM2+ TAM

**Countermarkers under review** — FCN1, S100A8, CXCL9, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r58 Monocyte-derived Mph · T6 no shared panel entry
- **TREM2_TAM** · local crosswalk only
- **4_ICIMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 4_ICIMac2 · Data 4 r86 · Data 6 r2355 — S100A8 r2363 -1.088, adj P 0
- **Mac_LA** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_LA · Macrophages r124
- **RTM_LA** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · RTM_LA · Macrophages r304
- **hMac4** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac4 · Fig. 5B r986
- **hMac5** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac5 · Fig. 5B r1109

## MYL.MDM.ifn1_antiviral

Type-I interferon ISG15+ TAM

**Positive marker follow-up**

Direct support. Coulton Supplementary Data 4 identifies 17_IFNMac3. Data 6 rows 8450 and 8451 report USP18 (+0.964) and CMPK2 (+0.933) in cluster 17, respectively, on the average log2 fold-change scale. These support an interferon response. Viral exposure remains unknown.

**Countermarkers under review** — FOLR2, LYVE1, FABP4, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r58 Monocyte-derived Mph · T6 no shared panel entry
- **ISG15_TAM** · local crosswalk only
- **17_IFNMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 17_IFNMac3 · Data 4 r363 · Data 6 r8397
- **Mac_IFN** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_IFN · Macrophages r94

## MYL.MDM.ifn2_chemokine_polarized~cxcl9_hi

Type-II IFN CXCL9+ chemokine-polarized TAM

**Countermarkers under review** — SPP1, FOLR2, FABP4, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r58 Monocyte-derived Mph · T6 countermarker overlap SPP1 r9 (Monocyte-derived Mph (poss. lowly expressed, non-unique, non-universal) vs Myeloid)
- **8_IFNGMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 8_IFNGMac · Data 4 r170 · Data 6 r3715 — SPP1 r3715 -3.179, adj P 0 / FOLR2 r3899 -0.442, adj P 1.083e-27
- **RTM_IFN** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · RTM_IFN · Macrophages r274 — SPP1 r301 +1.147, adj P 3.43e-57
- **hMac9** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMac9 · Fig. 5B r1927
- **DC4_FCGR3A** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · comparator · MoDC_FCGR3A · DCs r142

## MYL.MDM.inflammatory_cytokine

Inflammatory cytokine TAM

**Countermarkers under review** — FOLR2, FABP4, TREM2, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r58 Monocyte-derived Mph · T6 no shared panel entry
- **10_InflamMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 10_InflamMac · Data 4 r212 · Data 6 r4725
- **6_SPP1AREGMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 6_SPP1AREGMac · Data 4 r127 · Data 6 r3045 — FOLR2 r3121 -0.6996, adj P 4.04e-222 / TREM2 r3313 -0.3544, adj P 1.539e-79
- **7_IFNMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 7_IFNMac · Data 4 r148 · Data 6 r3469 — FOLR2 r3495 +0.5996, adj P 0
- **9_AngioMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 9_AngioMac · Data 4 r191 · Data 6 r4219 — FOLR2 r4322 -0.6616, adj P 1.971e-147 / TREM2 r4370 -0.5436, adj P 2.128e-207
- **Mono_IL1B** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · comparator · Mono_IL1B · Monocytes r73
- **MonoInter_CXCL10** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · comparator · MonoInter_CXCL10 · Monocytes r117
- **MAMs:S100A8+** · [Gonzalez 2022](https://pubmed.ncbi.nlm.nih.gov/35063085/) · candidate · MAMs:S100A8+ · S2 r333

## MYL.MDM.metallothionein_stress

Metallothionein heavy-metal TAM

**Countermarkers under review** — FOLR2, CXCL9, FCN1, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r56 Alveolar Mph MT-positive · T6 MT1M r9 (Alveolar Mph MT-positive (poss. lowly expressed, non-unique) vs Myeloid), MT1E r11 (Alveolar Mph MT-positive (poss. lowly expressed, non-unique) vs Myeloid)
- **11_MetalloMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 11_MetalloMac · Data 4 r234 · Data 6 r5026 — FOLR2 r5103 -0.3588, adj P 1.361e-70

## MYL.PAN.dissociation_stress

Dissociation-associated stress macrophage

**Countermarkers under review** — MKI67, TOP2A, FOLR2, FABP4. No unconditional exclusion.

- **5_StressMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 5_StressMac · Data 4 r108 · Data 6 r2662 — FOLR2 r2784 -0.5184, adj P 3.238e-107

## MYL.PAN.cell_cycle

Proliferating macrophage

**Countermarkers under review** — FCN1, S100A12, CD3D, MS4A1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r57 Alveolar Mph proliferating · T6 no shared panel entry
- **14_ProliMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 14_ProliMac · Data 4 r298 · Data 6 r6623
- **Mac_Prolif** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_Prolif · Macrophages r154
- **hMacCyc** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMacCyc · Fig. 5B r2225

## MYL.MON.classical_recruiting

Classical CD14+ monocyte

**Countermarkers under review** — FCGR3A, C1QA, FOLR2, FABP4. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r60 Classical monocytes · T6 S100A12 r9 (Classical monocytes (poss. lowly expressed, non-unique) vs Myeloid), FCN1 r10 (Classical monocytes (poss. lowly expressed, non-unique) vs Myeloid)
- **FCN1_Mono** · local crosswalk only
- **19_ClassMono** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · anchor · 19_ClassMono · Data 4 r405 · Data 6 r9895 — FCGR3A r10016 -0.7858, adj P 0 / C1QA r9909 -1.744, adj P 0 / FOLR2 r10024 -0.7667, adj P 1.915e-87
- **15_LYZMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · candidate · 15_LYZMac · Data 4 r320 · Data 6 r7660 — FOLR2 r7710 -0.6555, adj P 4.246e-73 / FABP4 r7778 +0.413, adj P 3.809e-131
- **Mac_ES** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · Mac_ES · Macrophages r184
- **hMono1** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMono1 · Fig. 5B r58
- **hMono3** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMono3 · Fig. 5B r214
- **Monocyte** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · Monocyte · S5 r569

## MYL.MON.nonclassical_patrolling

Non-classical CD16+ patrolling monocyte

**Positive marker follow-up**

Partial support. Zilionis Table S2 Fig. 5B reports hMono2 enrichment for PILRA (143), MTSS1 (169) and LYN (209). Guimaraes Data 5 monocyte row 43 spells the source Mono_FCGR3A. Retain Mono_FCG3RA only as a search spelling. Coulton Data 6 rows 12505 and 12680 place FCER1G and ITGB2 in cluster 22, an IFN macrophage comparator. Neither establishes patrolling behaviour. HLCA Table 6 also lists MTSS1 with a low-expression and non-uniqueness caveat, and FCER1G at the myeloid level.

**Countermarkers under review** — S100A12, VCAN, C1QA, FABP4. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r61 Non-classical monocytes · T6 FCER1G r6 (Myeloid vs Immune), MTSS1 r9 (Non-classical monocytes (poss. lowly expressed, non-unique) vs Myeloid)
- **Mono_FCG3RA [sic, as printed]** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · Mono_FCGR3A · Monocytes r43
- **hMono2** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMono2 · Fig. 5B r143
- **22_IFNMac** · [Coulton 2024](https://pubmed.ncbi.nlm.nih.gov/38969631/) · comparator · 22_IFNMac4 · Data 4 r468 · Data 6 r12076 — C1QA r12091 -2.367, adj P 0

## MYL.NEU.mature_canonical

Mature canonical neutrophil

**Countermarkers under review** — C1QA, CD1C, HLA-DRA, CD3D. No unconditional exclusion.

- **Neutrophils** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · Neutrophils · Broad r267
- **hNeutro1** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hNeutro1 · Fig. 3B r7
- **hNeutro3** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hNeutro3 · Fig. 3B r1273
- **Neutrophils** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · Neutrophils · S5 r591
- **NAN signature** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · Document S1 Table S4, separate TAN and NAN signatures.

## MYL.NEU.ifn_antiviral

Interferon-response neutrophil

**Positive marker follow-up**

Unresolved for hNeutro2. Zilionis Table S2 Fig. 5B row 2000 places GBP2 in hMac9. A [human neutrophil study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13710163/) distinguishes a GBP2-associated type II response from ISG15/RSAD2 type I responses. Keep the interferon class open when programmes overlap.

**Countermarkers under review** — C1QA, CD3D, MS4A1, FABP4. No unconditional exclusion.

- **hNeutro2** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · anchor · hNeutro2 · Fig. 3B r1076

## MYL.OCL.bone_resorbing@bon

Bone-resorbing osteoclast

**Countermarkers under review** — CD3D, MS4A1, BGLAP, FCN1. No unconditional exclusion.

- **Mature osteoclast (mature_OC)** · [Lei 2026](https://pubmed.ncbi.nlm.nih.gov/42787358/) · anchor · The atlas distinguishes mature osteoclasts from osteoclast-progenitor/monocyte. The mature_OC token remains unverified.
- **OC_mature (mature osteoclast)** · [Zhou 2020](https://pubmed.ncbi.nlm.nih.gov/33303760/) · candidate · Article uses OC_mature with CTSK and ACP5 and lower CD74 and CD14.
- **Osteoclasts** · [Kfoury 2021](https://pubmed.ncbi.nlm.nih.gov/34719426/) · candidate · Fig. 1E,G,H includes osteoclasts. Maturation equivalence remains open.

## MYL.LPM.peritoneal_serosal@per

Large peritoneal macrophage

**Countermarkers under review** — FCN1, S100A12, CD3D, MS4A1. No unconditional exclusion.

- **TIMD4hi LCM (large cavity macrophage)** · [Han 2024](https://pubmed.ncbi.nlm.nih.gov/38102487/) · anchor · Fig. 1b TIMD4+ subcluster. Preserve species and avoid assuming a human TIMD4-high equivalent.
- **C1Q+ CMs (Macrophages C1Q+, healthy peritoneal fluid)** · [Saris 2025](https://pubmed.ncbi.nlm.nih.gov/40246872/) · candidate · Article distinguishes C1Q+ CMs from C1Q+ mono-CMs.
- **GATA6+ large peritoneal macrophages** · [Yin 2026](https://pubmed.ncbi.nlm.nih.gov/40592367/) · candidate · Article discusses GATA6+ large peritoneal macrophages. Preserve species context.

## MYL.NEU.tumour_activated

Tumour-associated activated neutrophil

**Positive marker follow-up**

Partial support. Salcher Document S1 Table S4 (p. 16) omits BNIP3, NDRG1 and DDIT4 from its 18-gene TAN signature. Zilionis Table S2 Fig. 3B supports NDRG1 (1687) and BNIP3 (2036) in hNeutro5. DDIT4 maps to hNeutro1 (413). Salcher Fig. 6 supports relatively lower CXCR1 and SELL in TANs. Preserve the study comparison.

**Countermarkers under review** — CXCR1, SELL, C1QA, CD3D. No unconditional exclusion.

- **TAN signature** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · anchor · Document S1 Table S4, separate TAN and NAN signatures.
- **hNeutro4** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hNeutro4 · Fig. 3B r1459
- **hNeutro5** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hNeutro5 · Fig. 3B r1671

## DEN.CD1.cross_presenting

Cross-presenting cDC1

**Countermarkers under review** — CD1C, CLEC10A, LILRA4, C1QA. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r50 DC1 · T6 XCR1 r6 (DC1 vs Immune), CLEC9A r7 (DC1 vs Immune), CLNK r8 (DC1 vs Immune)
- **DC1_CLEC9A** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · DC1_CLEC9A · DCs r3
- **hDC1** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hDC1 · Fig. 4B r5
- **DC1 (human)** · [Maier 2020](https://pubmed.ncbi.nlm.nih.gov/32269339/) · candidate · human DC1 genes · S2 r16
- **cDC1** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · cDC1 · S5 r1623
- **cDC1** · local crosswalk only

## DEN.CD2.classical_mhc2

Classical antigen-presenting cDC2

**Countermarkers under review** — CLEC9A, XCR1, LILRA4, C1QA. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r51 DC2 · T6 PKIB r9 (DC2 (poss. lowly expressed, non-unique) vs Myeloid), CLEC10A r10 (DC2 (poss. lowly expressed, non-unique) vs Myeloid), CD1E r11 (DC2 (poss. lowly expressed, non-unique) vs Myeloid)
- **DC2_FCER1A** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · DC2B_FCER1A · DCs r93
- **MonoInter_CLEC10A** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · comparator · MonoInter_CLEC10A · Monocytes r103
- **hMonoDC** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hMonoDC · Fig. 5B r2069
- **DC2 (human)** · [Maier 2020](https://pubmed.ncbi.nlm.nih.gov/32269339/) · candidate · human DC2 genes · S2 r17 — C1QA r17 listed
- **cDC2** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · cDC2 · S5 r1625
- **cDC2:CD1C+/CLEC10A+** · [Gonzalez 2022](https://pubmed.ncbi.nlm.nih.gov/35063085/) · candidate · cDC2:CD1C+/CLEC10A+ · S2 r483
- **C01_cDC2_CXCR4hi** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · candidate · C01_cDC2_CXCR4hi · S4B r3
- **cDC2** · local crosswalk only

## DEN.CD2.langerhans_mucosal

Langerhans-like CD1A+ cDC2

**Countermarkers under review** — CLEC9A, LILRA4, C1QA, FCN1. No unconditional exclusion.

- **DC2_CD207** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · DC2_CD207 · DCs r112
- **hDC2** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hDC2 · Fig. 4B r231 — C1QA r240 enriched, FDR 9.967e-58
- **C02_cDC2_CD1A** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · candidate · C02_cDC2_CD1A · S4B r3

## DEN.CD2.inflammatory_cytokine

Inflammatory NF-kB cDC2

**Countermarkers under review** — CLEC9A, LILRA4, LAMP3, C1QA. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r51 DC2 · T6 no shared panel entry
- **C03_cDC2_IL1B** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · anchor · C03_cDC2_IL1B · S4B r3
- **DC2_AREG** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · DC2A_AREG · DCs r33
- **DC_CXCL8** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · DC2_CXCL8 · DCs r63

## DEN.CD2.ifn_activated

Interferon-activated cDC2

**Countermarkers under review** — CLEC9A, LILRA4, C1QA, FABP4. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r51 DC2 · T6 no shared panel entry
- **C05_cDC2_ISG15** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · anchor · C05_cDC2_ISG15 · S4B r3
- **C06_cDC2_CXCL9** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · candidate · C06_cDC2_CXCL9 · S4B r3

## DEN.DC3.monocyte_like_inflammatory

Monocyte-like inflammatory DC3

**Countermarkers under review** — CLEC9A, LILRA4, LAMP3, CCR7. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r51 DC2 · T6 no shared panel entry
- **DC3_CD14** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · MoDC_CD14 · DCs r172
- **C04_cDC2_FCN1** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · candidate · C04_cDC2_FCN1 · S4B r3

## DEN.MRG.immunoregulatory_migratory

Mature immunoregulatory mregDC

**Countermarkers under review** — CLEC9A, CD1C, LILRA4, C1QA. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r52 Migratory DCs · T6 LAD1 r6 (Migratory DCs vs Immune), CCL19 r7 (Migratory DCs vs Immune)
- **mregDC (human)** · [Maier 2020](https://pubmed.ncbi.nlm.nih.gov/32269339/) · anchor · human mregDC genes · S2 r18
- **mregDC_LAMP3** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · candidate · Activated DC · S2 r3
- **Migratory_DC** · [Cheng 2021 (DC tables)](https://pubmed.ncbi.nlm.nih.gov/33545035/) · candidate · Migratory DC · S2 r3
- **hDC3** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hDC3 · Fig. 4B r860
- **DC_LAMP3** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · candidate · DC_LAMP3 · DCs r202
- **DC mature** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · DC mature · S5 r383
- **mregDC_LAMP3** · local crosswalk only

## DEN.PDC.type1_ifn_producing

Plasmacytoid dendritic cell

**Countermarkers under review** — CLEC9A, CD1C, C1QA, CD3D. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r53 Plasmacytoid DCs · T6 LILRA4 r8 (Plasmacytoid DCs vs Immune)
- **pDC** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · Plasmacytoid Dendritic Cells · Broad r92
- **hpDC** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · candidate · hpDC · Fig. 4B r1097
- **pDC** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · pDC · S5 r1635
- **pDC** · local crosswalk only

## MST.MCT.tryptase_granule_homeostatic

Canonical tryptase-granule mast cell

**Countermarkers under review** — C1QA, CSF3R, CD3D, MS4A1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r62 Mast cells · T6 MS4A2 r6 (Mast cells vs Immune), SLC18A2 r7 (Mast cells vs Immune)
- **Mast cells** · [Guimaraes 2024](https://pubmed.ncbi.nlm.nih.gov/38972873/) · anchor · Mast Cells · Broad r209
- **Mast cell** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · candidate · Mast cell · S5 r541
- **Mast** · local crosswalk only

## MST.MCT.chymase_inflammatory

Activated chymase-cytokine mast cell

**Countermarkers under review** — C1QA, CSF3R, CD3D, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r62 Mast cells · T6 no shared panel entry
- **hMast2** · [Zilionis 2019](https://pubmed.ncbi.nlm.nih.gov/30979687/) · anchor · hMast2 · Fig. S2J r26

## TCL.CD8.naive_quiescent

CD8+ naive / stem-memory T cell

**Countermarkers under review** — VIM, DKK3, CLDND1, TRAT1, ANXA1, DUSP2. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 CD8A r8 (CD8 T cells (poss. lowly expressed, non-unique) vs Lymphoid)
- **CD8 Tn (naive)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD8_c3_Tn · S3 r153
- **CD8 Tn TCF7** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c13_Tn_TCF7 · S3 r627
- **CD8 Naive (TN) cluster 12** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 12 · S4 r8 — CLDND1 r348 -1.022, adj P 0.01259 / DUSP2 r42 -2.621, adj P 9.967e-90
- **Tcm/Naive cytotoxic T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Tcm/Naive cytotoxic T cells · v2 Main r90
- **CD8 naive-like (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · candidate · CD8_NaiveLike · Human signatures r4
- **naive/memory programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Naïve/memory · S1 r3
- **decoupled naive/memory programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Article cites Table S3 for three decoupled programmes. Preserve as programme only.

## TCL.CD8.central_memory

CD8+ central memory T cell

**Countermarkers under review** — SELL, LEF1, LTB, FOXP1, PASK, FLT3LG. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 no shared panel entry
- **CD8 Memory (TM) cluster 2** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · anchor · Cluster 2 · S4 r8
- **CD8 Tcm (central memory)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c6_Tcm · S3 r303

## TCL.CD8.effector_memory

CD8+ transitional effector memory T cell

**Countermarkers under review** — CCR7, SELL, HAVCR2, FOXP3. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 CCL5 r7 (Lymphoid vs Immune), CD8A r8 (CD8 T cells (poss. lowly expressed, non-unique) vs Lymphoid), CD8B r9 (CD8 T cells (poss. lowly expressed, non-unique) vs Lymphoid)
- **CD8 effector memory (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · anchor · CD8_EffectorMemory · Human signatures r4
- **CD8 t-Teff (transitional effector)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c0_t-Teff · S3 r3
- **CD8 Teff SEMA4A** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c11_Teff_SEMA4A · S3 r527
- **CD8 Effector memory (TEM) cluster 1** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 1 · S4 r8
- **Tem/Trm cytotoxic T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Tem/Trm cytotoxic T cells · v2 Main r92

## TCL.CD8.cytotoxic_effector

CD8+ cytotoxic effector / TEMRA T cell

**Positive marker follow-up**

Broader effector evidence. Chu Table S3 CD8_c2_Teff has no GZMA entry among the top 50. Gonzalez Table S2 lists GZMA for CD8 EM (Stromal Markers row 96) and in the cytotoxicity signature (row 16). Keep effector memory separate.

[PMID 35063085](https://pubmed.ncbi.nlm.nih.gov/35063085/)

**Countermarkers under review** — CCR7, TCF7, CXCL13, FOXP3. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 no shared panel entry
- **CD8 Teff (effector)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD8_c2_Teff · S3 r103
- **CD8 Teff KLRG1** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c8_Teff_KLRG1 · S3 r403
- **CD8 Teff CD244** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c10_Teff_CD244 · S3 r477
- **Tem/Temra cytotoxic T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Tem/Temra cytotoxic T cells · v2 Main r93
- **decoupled effector programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Article cites Table S3 for three decoupled programmes. Preserve as programme only.

## TCL.CD8.tissue_resident_memory

CD8+ tissue-resident memory T cell

**Countermarkers under review** — S1PR1, S1PR5, SELL, CCR7. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 no shared panel entry
- **CD8 Trm (resident memory)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD8_c12_Trm · S3 r577
- **Trm cytotoxic T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Trm cytotoxic T cells · v2 Main r94

## TCL.CD8.precursor_exhausted

CD8+ precursor-exhausted T cell

**Countermarkers under review** — FGFBP2, CX3CR1, S1PR5, FOXP3. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 no shared panel entry
- **CD8 precursor exhausted (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · anchor · CD8_Tpex · Human signatures r4
- **CD8 p-Tex (precursor exhausted)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c7_p-Tex · S3 r353
- **CD8 Progenitor exhausted (TPE) cluster 4** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 4 · S4 r8

## TCL.CD8.terminal_exhaustion

CD8+ terminally exhausted T cell

**Countermarkers under review** — TCF7, CCR7, SELL, FGFBP2. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r47 CD8 T cells · T6 no shared panel entry
- **CD8 Tex (exhausted)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD8_c1_Tex · S3 r53
- **CD8 Terminally exhausted (TTE) cluster 0** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 0 · S4 r8 — TCF7 r38 -2.323, adj P 0 / CCR7 r36 -2.028, adj P 0
- **CD8 Terminally exhausted (TTE) cluster 8** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 8 · S4 r8 — TCF7 r96 -1.434, adj P 1.432e-15
- **CD8 Terminally exhausted (TTE) cluster 11** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 11 · S4 r8 — TCF7 r62 -2.835, adj P 1.735e-18 / CCR7 r51 -1.676, adj P 6.194e-22
- **CD8 terminally exhausted (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · candidate · CD8_Tex · Human signatures r4
- **chronic activation programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Chronic activation · S1 r3
- **decoupled dysfunction programme (72 genes)** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Article cites Table S3 for three decoupled programmes. Preserve as programme only.

## TCL.CD4.naive_quiescent

CD4+ naive helper T cell

**Countermarkers under review** — ANXA1, LMNA, VIM, CXCR4, MYADM, ZFP36. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 CD40LG r8 (CD4 T cells (poss. lowly expressed, non-unique, non-universal) vs Lymphoid), CD4 r11 (CD4 T cells (poss. lowly expressed, non-unique, non-universal) vs Lymphoid)
- **CD4 naive-like (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · anchor · CD4_NaiveLike · Human signatures r4
- **CD4 Tn (naive)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c2_Tn · S5 r103
- **CD4 Tn FHIT** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c6_Tn_FHIT · S5 r270
- **CD4 Tn TCEA3** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c7_Tn_TCEA3 · S5 r311
- **CD4 Tn TCF7 SLC40A1** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c9_Tn_TCF7_SLC40A1 · S5 r411
- **CD4 Tn LEF1 ANKRD55** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c10_Tn_LEF1_ANKRD55 · S5 r461
- **Tcm/Naive helper T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Tcm/Naive helper T cells · v2 Main r91

## TCL.CD4.central_effector_memory

CD4+ central/effector memory helper T cell

**Countermarkers under review** — SELL, LEF1, TCF7, MAL, NOSIP, RIPOR2. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 no shared panel entry
- **CD4 Tcm (central memory)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD4_c0_Tcm · S5 r3
- **Tem/Effector helper T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Tem/Effector helper T cells · v2 Main r95

## TCL.CD4.th1_effector

CD4+ Th1 effector helper T cell

**Countermarkers under review** — FOXP3, RORC, CXCL13, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 CCL5 r7 (Lymphoid vs Immune), CD40LG r8 (CD4 T cells (poss. lowly expressed, non-unique, non-universal) vs Lymphoid), TNFRSF25 r9 (CD4 T cells (poss. lowly expressed, non-unique, non-universal) vs Lymphoid), CD4 r11 (CD4 T cells (poss. lowly expressed, non-unique, non-universal) vs Lymphoid)
- **CD4 Th1-like (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · anchor · Th1 · Human signatures r4
- **Type 1 helper T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Type 1 helper T cells · v2 Main r98
- **Tem/Effector helper T cells PD1+** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Tem/Effector helper T cells PD1+ · v2 Main r96

## TCL.CD4.th17_mucosal

CD4+ Th17 helper T cell

**Countermarkers under review** — FOXP3, GZMB, TBX21, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 no shared panel entry
- **Th17** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD4_c8_Tf17 · S5 r361
- **Type 17 helper T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Type 17 helper T cells · v2 Main r99

## TCL.CD4.follicular_helper

CD4+ follicular / CXCL13+ helper T cell

**Countermarkers under review** — FOXP3, CCR7, SELL, KLRG1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 no shared panel entry
- **Tfh (follicular helper)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD4_c3_Tfh · S5 r120
- **Tfh c0 (naive-like)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Tfh_c0_Naive-like · S8 r3 — CCR7 r24 +0.4566, adj P 7.164e-101 / SELL r49 +0.3383, adj P 1.916e-70
- **Tfh c1 (mature)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Tfh_c1_Mature · S8 r53
- **Tfh c2 (transitional)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Tfh_c2_Transitional · S8 r103
- **Tfh c3 (cytotoxic)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Tfh_c3_Cytotoxic · S8 r153
- **Tfh c4 (IL2RA)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Tfh_c4_IL2RA · S8 r203
- **CD4 Tfh (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · candidate · Tfh · Human signatures r4
- **Follicular helper T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Follicular helper T cells · v2 Main r82

## TCL.CD4.cytotoxic_effector

CD4+ cytotoxic effector T cell

**Countermarkers under review** — FOXP3, CCR7, SELL, CD8A. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 CCL5 r7 (Lymphoid vs Immune), CD4 r11 (CD4 T cells (poss. lowly expressed, non-unique, non-universal) vs Lymphoid)
- **CD4 CTL** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD4_c5_CTL · S5 r220
- **Memory CD4+ cytotoxic T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Memory CD4+ cytotoxic T cells · v2 Main r86

## TCL.TRG.resting_circulating

Resting / naive-like regulatory T cell

**Countermarkers under review** — CCR8, LAYN, GZMB, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 no shared panel entry
- **Treg c1 (naive-like)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · Treg_c1_Naive-like · S7 r10
- **Treg(diff)** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Treg(diff) · v2 Main r97

## TCL.TRG.activated_resident

Activated tumour-resident Treg

**Countermarkers under review** — CD8A, GZMB, FGFBP2, SELL. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r46 CD4 T cells · T6 no shared panel entry
- **Treg** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD4_c1_Treg · S5 r53
- **Treg c0** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Treg_c0 · S7 r3
- **Treg c2 (activated)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Treg_c2_Activated · S7 r50
- **Treg c3 (Th2-like)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Treg_c3_Th2-like · S7 r100
- **Treg c4 (TNFRSF13B)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Treg_c4_TNFRSF13B · S7 r103
- **Treg c6 (LRRC32)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Treg_c6_LRRC32 · S7 r191 — SELL r212 +0.2628, adj P 5.405e-15
- **Treg (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · candidate · Treg · Human signatures r4
- **Regulatory T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Regulatory T cells · v2 Main r88
- **CD8 Treg-like cluster 9** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · comparator · Cluster 9 · S4 r8 — CD8A r35 -0.7932, adj P 1.129e-50 / SELL r67 +0.8106, adj P 5.864e-20

## TCL.INN.mait_type17

MAIT innate-like T cell

**Countermarkers under review** — FOXP3, CCR7, TRDC, CXCL13. No unconditional exclusion.

- **MAIT** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · MAIT_c2 · S9 r103
- **MAIT-like c1** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · MAIT-like_c1 · S9 r53
- **MAIT cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · MAIT cells · v2 Main r85

## TCL.INN.gamma_delta_cytotoxic

Gamma-delta cytotoxic T cell

**Countermarkers under review** — CD4, FOXP3, CCR7, SELL. No unconditional exclusion.

- **Tgd (gamma-delta) c3** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · Tgd_c3 · S9 r153 — SELL r157 +1.253, adj P 0
- **CD8 Gamma-delta-like cluster 10** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 10 · S4 r8
- **gamma-delta T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · gamma-delta T cells · v2 Main r84
- **CRTAM+ gamma-delta T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · CRTAM+ gamma-delta T cells · v2 Main r83

## TCL.INN.nk_like_cytotoxic

NK-like / KIR+ innate-like T cell

**Positive marker follow-up**

Direction conflict. Oliveira Supplementary Table 4, cluster 7 CD8 NK like-T, row 100 reports PRF1 average log fold change −0.705, adjusted P = 0.00135. Chu Table S3 row 129 is positive in CD8_c2_Teff. Withhold PRF1 as positive evidence for the Oliveira population. NKT identity remains unresolved.

**Countermarkers under review** — CCR7, TCF7, FOXP3, CXCL13. No unconditional exclusion.

- **NKT c0 (FCGR3A GZMB)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · NKT_c0_FCGR3A_GZMB · S9 r3
- **NKT c4** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · NKT_c4 · S9 r203 — CXCL13 r216 +0.9484, adj P 6.721e-140
- **CD8 Tsen (senescent-like)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD8_c9_Tsen · S3 r453
- **CD8 NK-like cluster 7** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 7 · S4 r8 — TCF7 r27 +0.86, adj P 2.057e-51 / CXCL13 r30 -4.867, adj P 4.084e-48
- **NKT cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · NKT cells · v2 Main r87

## TCL.PAN.ifn_antiviral

Interferon-response T cell programme

**Countermarkers under review** — MKI67, TOP2A, HSPA6, C1QA. No unconditional exclusion.

- **CD8 Tisg (interferon-stimulated genes)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD8_c5_Tisg · S3 r253
- **CD4 Tisg (interferon-stimulated genes)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c11_Tisg · S5 r511
- **activation/interferon response programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Activation/interferon response · S1 r3

## TCL.PAN.dissociation_stress

Dissociation-associated stress T cell

**Countermarkers under review** — MKI67, TOP2A, CCR7, SELL. No unconditional exclusion.

- **CD8 Tstr (stress response)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · anchor · CD8_c4_Tstr · S3 r203
- **CD4 Tstr (stress response)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · CD4_c4_Tstr · S5 r170
- **Treg c5 (stressed)** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · Treg_c5_Stressed · S7 r141
- **CD8 Acutely activated (TAct) cluster 3** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · candidate · Cluster 3 · S4 r8
- **CD8 early activation (human)** · [Andreatta 2021 (human)](https://pubmed.ncbi.nlm.nih.gov/34017005/) · candidate · CD8_EarlyActiv · Human signatures r4
- **AP-1/stress response programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · AP-1/stress response · S1 r3

## TCL.PAN.cell_cycle

Proliferating T cell programme

**Countermarkers under review** — CCR7, SELL, KLF2, TXNIP. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r48 T cells proliferating · T6 MKI67 r10 (T cells proliferating vs Lymphoid)
- **CD8 Proliferating (TProl) cluster 5** · [Oliveira 2021](https://pubmed.ncbi.nlm.nih.gov/34290406/) · anchor · Cluster 5 · S4 r8
- **cell cycle programme** · [Tooley 2024 (CD8 programmes)](https://pubmed.ncbi.nlm.nih.gov/38959885/) · candidate · Cell cycle · S1 r3
- **Cycling T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Cycling T cells · v2 Main r19
- **Cycling gamma-delta T cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Cycling gamma-delta T cells · v2 Main r16
- **Proliferative c0 CD8 KLRD1 GZMB CCL4/5** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c0_CD8_KLRD1_GZMB_CCL4/5 · S10 r3
- **Proliferative c1 CD4 CD40LG IL7R** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c1_CD4_CD40LG_IL7R · S10 r53
- **Proliferative c2 DNT** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c2_DNT · S10 r103
- **Proliferative c3 DNT GZMK+** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c3_DNT_GZMK+ · S10 r109
- **Proliferative c4 CD8 C1QBP MT1G/X/E** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c4_CD8_C1QBP_MT1G/X/E · S10 r159
- **Proliferative c5 CD8 CXCL13 CCL3/4/5 PD-1** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c5_CD8_CXCL13_CCL3/4/5_PD-1 · S10 r209
- **Proliferative c6 Treg** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c6_Treg · S10 r259 — SELL r295 +0.5052, adj P 2.01e-110
- **Proliferative c7 CD8 GZMK NKG7 LAG3 PRF1** · [Chu 2023](https://pubmed.ncbi.nlm.nih.gov/37248301/) · candidate · P_c7_CD8_GZMK_NKG7_LAG3_PRF1 · S10 r309 — SELL r326 +0.7513, adj P 1.819e-25

## NKC.DIM.cytotoxic_effector

Cytotoxic CD56dim NK1

**Countermarkers under review** — GZMK, XCL1, SELL, CD3D. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r49 NK cells · T6 GNLY r8 (NK cells vs Lymphoid), SPON2 r9 (NK cells vs Lymphoid), FCGR3A r10 (NK cells vs Lymphoid)
- **NK1** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · anchor · NK_1 · three clusters r3
- **NK1A** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · candidate · NK1A · six clusters r3
- **NK1B** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · candidate · NK1B · six clusters r14
- **NK1C** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · candidate · NK1C · six clusters r54
- **group 3 (effector CD56dim)** · [Netskar 2024](https://pubmed.ncbi.nlm.nih.gov/38956379/) · candidate · group 3 · nhood markers r2 — GZMK r4908 -0.0008898, adj P 1 / XCL1 r13153 -0.4098, adj P 0.03853 / SELL r10300 -0.003337, adj P 1 / CD3D r1800 -0.2264, adj P 0.009521
- **group 5 (activated CD56dim)** · [Netskar 2024](https://pubmed.ncbi.nlm.nih.gov/38956379/) · candidate · group 5 · nhood markers r2 — GZMK r4908 -0.31, adj P 0.04515 / XCL1 r13153 -0.3277, adj P 0.3536 / SELL r10300 -0.1083, adj P 0.8137 / CD3D r1800 -0.1122, adj P 0.8881
- **group 6 (typical CD56dim)** · [Netskar 2024](https://pubmed.ncbi.nlm.nih.gov/38956379/) · candidate · group 6 · nhood markers r2 — GZMK r4908 -0.4923, adj P 0.0006583 / XCL1 r13153 -0.5892, adj P 0.009282 / SELL r10300 -0.1329, adj P 0.3074 / CD3D r1800 -0.04894, adj P 0.8712
- **NK1** · local crosswalk only

## NKC.BRI.immunoregulatory_chemokine

Immunoregulatory CD56bright NK2

**Countermarkers under review** — FGFBP2, SPON2, FCGR3A, CD3D. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r49 NK cells · T6 countermarker overlap SPON2 r9 (NK cells vs Lymphoid), countermarker overlap FCGR3A r10 (NK cells vs Lymphoid)
- **NK2** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · anchor · NK_2 · three clusters r114
- **NK2** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · anchor · NK2 · six clusters r224
- **NKint** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · candidate · NKint · six clusters r121
- **group 2 (typical CD56bright)** · [Netskar 2024](https://pubmed.ncbi.nlm.nih.gov/38956379/) · candidate · group 2 · nhood markers r2 — FGFBP2 r4135 -0.9452, adj P 2.611e-16 / SPON2 r11161 -0.7396, adj P 2.202e-12 / FCGR3A r4080 -0.7043, adj P 3.557e-11 / CD3D r1800 -0.1767, adj P 0.01609
- **NK2** · local crosswalk only

## NKC.ADP.memory_adaptive

Adaptive memory-like NK3

**Positive marker follow-up**

Direct, shared. Rebuffet six-cluster DEG sheet NK3 row 379 reports KLRC3 (+0.512 average log2 fold change). The three-cluster sheet lacks that row. NK2 expression limits specificity. Preserve the cluster resolution in the citation. CD3D and CD3E have positive effects in both NK3 comparisons. Check lineage separately before interpreting this overlap.

**Countermarkers under review** — CD3D, CD3E, KLRC1, FCER1G. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r49 NK cells · T6 CCL5 r7 (Lymphoid vs Immune)
- **NK3** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · anchor · NK_3 · three clusters r41 — CD3D r75 +0.8357, adj P 5.276e-145 / CD3E r42 +1, adj P 0
- **NK3** · [Rebuffet 2024](https://pubmed.ncbi.nlm.nih.gov/38956378/) · anchor · NK3 · six clusters r367 — CD3D r373 +0.7972, adj P 0 / CD3E r372 +0.8354, adj P 0
- **group 4 (adaptive CD56dim)** · [Netskar 2024](https://pubmed.ncbi.nlm.nih.gov/38956379/) · candidate · group 4 · nhood markers r2 — CD3D r1800 +0.3612, adj P 1.001e-9 / CD3E r1801 +0.2893, adj P 0.00001549 / KLRC1 r5959 -0.2001, adj P 1 / FCER1G r4072 -0.4604, adj P 0.0001941
- **NK3** · local crosswalk only

## NKC.PAN.dissociation_stress

Dissociation-associated stress NK cell

**Countermarkers under review** — FGFBP2, SPON2, FCGR3A, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r49 NK cells · T6 countermarker overlap SPON2 r9 (NK cells vs Lymphoid), countermarker overlap FCGR3A r10 (NK cells vs Lymphoid)
- **group 1 (stressed CD56bright)** · [Netskar 2024](https://pubmed.ncbi.nlm.nih.gov/38956379/) · anchor · group 1 · nhood markers r2 — FGFBP2 r4135 -0.5173, adj P 0.03106 / SPON2 r11161 -0.4842, adj P 0.01851 / FCGR3A r4080 -0.3761, adj P 0.09183 / MKI67 r7013 -0.001417, adj P 0.981

## BPL.BNA.naive_follicular

Naive / follicular resting B cell

**Countermarkers under review** — JCHAIN, XBP1, MZB1, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r44 B cells · T6 MS4A1 r6 (B cells vs Immune)
- **C1 mature naive B** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C1_CD27-/IGHD+ · B-cell r2
- **Naive B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Naive B cells · v2 Main r8
- **Follicular B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Follicular B cells · v2 Main r3

## BPL.BMEM.classical_memory

Classical memory B cell

**Countermarkers under review** — IGHD, TCL1A, XBP1, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r44 B cells · T6 MS4A1 r6 (B cells vs Immune)
- **C3 IgM- GC-memory B (class-switched)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C3_CD27+/IGHM- · B-cell r82
- **C2 IgM+ GC-memory B** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C2_CD27+/IGHM+ · B-cell r42
- **Memory B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Memory B cells · v2 Main r6

## BPL.BMEM.atypical_extrafollicular

Atypical extrafollicular memory B cell

**Countermarkers under review** — IGHD, TCL1A, CR2, XBP1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r44 B cells · T6 no shared panel entry
- **Age-associated B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · anchor · Age-associated B cells · v2 Main r7

## BPL.BGC.germinal_centre

Germinal-centre B cell

**Positive marker follow-up**

Partial support. Dominguez Conde v2 Main row 5 lists POU2AF1, CD40 and SUGCT. [Turner et al., Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC7566073/) supports RGS13 and SERPINA9 in human germinal centres. Qian Fig. 5b also links RGS13 to GC-independent memory. MS4A1 supports B lineage. MARCKSL1 and HMGN1 remain unresolved. Qian Table S5 C4 rows 122, 124, 126, 138 and 160 contain all five queried genes in the comparator. [Human tonsil Fig. 1D](https://pmc.ncbi.nlm.nih.gov/articles/PMC10132144/) independently supports RGS13 in GC B cells.

**Countermarkers under review** — IGHD, XBP1, JCHAIN, PRDM1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r44 B cells · T6 MS4A1 r6 (B cells vs Immune)
- **Germinal center B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · anchor · Germinal center B cells · v2 Main r5
- **C4 GC-independent memory B** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · comparator · C4_CD27+/CD38+ · B-cell r122

## BPL.BGC.cell_cycle

Proliferating / dark-zone B cell

**Positive marker follow-up**

Cycling context only. Dominguez Conde v2 Main row 4 lists MKI67, SUGCT and AICDA. Row 14 lists MKI67, TOP2A and CD19 in cycling B cells. UBE2C, BIRC5, NUSAP1, CENPF and PCNA lack specific support for proliferating germinal-centre cells in those lists. Keep GC identity separate from cycling. The [Human Tonsil Cell Atlas, Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10869140/) explicitly includes non-proliferating dark-zone cells. Do not equate cycling with dark-zone localization. See the [authors’ repository](https://github.com/massonix/HCATonsilData).

**Countermarkers under review** — IGHD, XBP1, PRDM1, SDC1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r44 B cells · T6 no shared panel entry
- **Proliferative germinal center B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · anchor · Proliferative germinal center B cells · v2 Main r4
- **Cycling B cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Cycling B cells · v2 Main r14

## BPL.PLC.systemic_humoral

Systemic class-switched IgG plasma cell

**Countermarkers under review** — MS4A1, CD19, IGHD, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r45 Plasma cells · T6 no shared panel entry
- **C5 IgG+ plasma cells (mature, PRDM1 high)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C5_IGHG1+/PRDM1-high · B-cell r162
- **C6 IgG+ plasma cells (immature, PRDM1 low)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C6_IGHG1+/PRDM1-low · B-cell r202
- **Plasma cells** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · candidate · Plasma cells · v2 Main r77

## BPL.PLC.mucosal_secretory

Mucosal secretory IgA plasma cell

**Countermarkers under review** — MS4A1, CD19, IGHD, MKI67. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r45 Plasma cells · T6 TNFRSF17 r6 (Plasma cells vs Immune)
- **C7 IgA+ plasma cells (mature, PRDM1 high)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · anchor · C7_IGHA1+/PRDM1-high · B-cell r242
- **C8 IgA+ plasma cells (immature, PRDM1 low)** · [Qian 2020](https://pubmed.ncbi.nlm.nih.gov/32561858/) · candidate · C8_IGHA1+/PRDM1-low · B-cell r282

## BPL.PLC.proliferating_plasmablast

Proliferating plasmablast

**Countermarkers under review** — MS4A1, IGHD, TCL1A, PAX5. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r45 Plasma cells · T6 no shared panel entry
- **Plasmablasts** · [Dominguez Conde 2022](https://pubmed.ncbi.nlm.nih.gov/35549406/) · anchor · Plasmablasts · v2 Main r78

## HOS.HEP.hepatic_parenchyma@liv

Hepatocyte

**Countermarkers under review** — PTPRC, PECAM1, DCN, KRT19. No unconditional exclusion.

- **Cluster 1 hepatocytes** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 1 · MOESM4 r1 — PTPRC r2225 -1.822, adj P 1.813e-124 / PECAM1 r741 -0.5382, adj P 3.335e-58
- **hepatocytes** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Hepatocytes in PON1 specificity record. Label check only.

## HOS.CHO.biliary_epithelial@liv

Cholangiocyte

**Countermarkers under review** — PTPRC, PECAM1, ALB, DCN. No unconditional exclusion.

- **Cluster 17 cholangiocytes** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 17 · MOESM4 r1 — PTPRC r2275 -1.715, adj P 1.545e-8 / PECAM1 r694 -0.4891, adj P 0.1864
- **cholangiocytes** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Cholangiocytes in SFRP5 specificity record. Label check only.

## HOS.AST.cns_glial_support@cns

Astrocyte

**Countermarkers under review** — PTPRC, PECAM1, MOG, PDGFRA. No unconditional exclusion.

- **Astrocyte** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · anchor · MOESM6 C2 - Astrocyte DEGs is subset-specific.
- **Astrocyte** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Check the neuroimmune or glial compartment separately. Vascular tables cannot verify this alias.
- **astrocytes** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Astrocytes in NFATC4 specificity record. Label check only.

## HOS.OLI.cns_myelinating@cns

Oligodendrocyte

**Countermarkers under review** — PTPRC, PECAM1, AQP4, PDGFRA. No unconditional exclusion.

- **Oligodendrocyte** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · anchor · Article separates oligodendrocytes from precursors. Vascular-coupled cells are a subset.
- **Oligodendrocyte** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Check the neuroimmune or glial compartment separately. Vascular tables cannot verify this alias.
- **oligodendrocytes** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Oligodendrocytes in CAPN3 specificity record. Label check only.

## HOS.OPC.cns_myelin_progenitor@cns

Oligodendrocyte precursor cell

**Countermarkers under review** — PTPRC, PECAM1, MOG, AQP4. No unconditional exclusion.

- **OPC** · [Garcia 2022](https://pubmed.ncbi.nlm.nih.gov/35158371/) · anchor · Article spells out oligodendrocyte precursor cells. OPC is an abbreviation.
- **OPC** · [Winkler 2022](https://pubmed.ncbi.nlm.nih.gov/35084939/) · candidate · Check the neuroimmune or glial compartment separately. Vascular tables cannot verify this alias.
- **oligodendrocyte progenitor cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Oligodendrocyte progenitor cells in VCAN specificity record. Label check only.

## HOS.AT1.alveolar_gas_barrier@lng

Alveolar type 1 cell

**Countermarkers under review** — PTPRC, PECAM1, SFTPC, DCN. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r22 AT1 · T6 CLIC5 r9 (AT1 vs Alveolar epithelium)
- **Alveolar cell type 1** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · anchor · Alveolar cell type 1 · S5 r4
- **alveolar cells type 1** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Alveolar cells type 1 in CLIC5 specificity record. Label check only.

## HOS.AT2.alveolar_surfactant_secretory@lng

Alveolar type 2 cell

**Countermarkers under review** — PTPRC, PECAM1, AGER, DCN. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r23 AT2 · T6 no shared panel entry
- **Alveolar cell type 2** · [Salcher 2022](https://pubmed.ncbi.nlm.nih.gov/36368318/) · anchor · Alveolar cell type 2 · S5 r10
- **alveolar cells type 2** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Alveolar cells type 2 in ROS1 specificity record. Label check only.

## HOS.OSB.bone_forming@bon

Bone-forming osteoblast

**Countermarkers under review** — PTPRC, PECAM1, CTSK, CD3D. No unconditional exclusion.

- **Osteoblast** · [Bandyopadhyay 2024](https://pubmed.ncbi.nlm.nih.gov/38714197/) · anchor · Marrow atlas, Figs. 2 and S3. Keep progenitors separate from differentiated osteoblasts.

## HOS.ERY.erythroid_progenitor@bon

Erythroid progenitor

**Countermarkers under review** — PTPRC, PECAM1, DCN, CD3D. No unconditional exclusion.

- **erythrocyte progenitors** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Erythrocyte progenitors in SLC4A1 specificity record. Label check only.

## HOS.HSP.hematopoietic_progenitor@bon

Hematopoietic stem and progenitor cell

**Countermarkers under review** — CD3D, MS4A1, PECAM1, DCN. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r43 Hematopoietic stem cells · T6 CRHBP r6 (Hematopoietic stem cells vs Immune)
- **HSPC** · [Bandyopadhyay 2024](https://pubmed.ncbi.nlm.nih.gov/38714197/) · candidate · Marrow atlas, Figs. 2 and S3. Keep progenitors separate from differentiated osteoblasts.
- **hematopoietic stem cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Hematopoietic stem cells in CDH7 specificity record. Label check only.

## HOS.SCH.peripheral_nerve_glial

Schwann cell

**Countermarkers under review** — PTPRC, PECAM1, DCN, MOG. No unconditional exclusion.

- **schwann cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Schwann cells in CDH19 specificity record. Label check only.

## HOS.NRN.cns_synaptic_neuron@cns

CNS neuron

**Positive marker follow-up**

Parent support. HPA v26 brain group enrichment places TUBB3, SCRT1 and LRTM2 across neuronal classes including excitatory and inhibitory neurons. This supports neuronal identity without resolving synaptic activity.

**Countermarkers under review** — PTPRC, PECAM1, AQP4, MOG. No unconditional exclusion.

- **brain neurons (excitatory, inhibitory, other)** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Brain excitatory neurons in ATP1A3 specificity record. Label check only.

## HOS.ADC.adrenal_steroidogenic@adr

Adrenal cortical cell

**Countermarkers under review** — PTPRC, PECAM1, DCN, TH. No unconditional exclusion.

- **adrenal cortex cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Adrenal cortex cells in SCARB1 specificity record. Label check only.

## HOS.CHR.adrenal_catecholaminergic@adr

Chromaffin cell

**Countermarkers under review** — PTPRC, PECAM1, DCN, CYP11B1. No unconditional exclusion.

- **adrenal medulla cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Adrenal medulla cells in CYB561 specificity record. Label check only.
- **Chromaffin cells** · [Bedoya-Reina 2021](https://pubmed.ncbi.nlm.nih.gov/34493726/) · anchor · Article discusses human chromaffin cells. Developmental stage remains relevant.

## HOS.KER.epidermal_barrier@skn

Keratinocyte

**Countermarkers under review** — PTPRC, PECAM1, DCN, MLANA. No unconditional exclusion.

- **Keratinocytes** · [Reynolds 2021](https://pubmed.ncbi.nlm.nih.gov/33479125/) · candidate · Fig. 4A separates four keratinocyte groups. KRT5 and KRT14 support undifferentiated basal cells.
- **keratinocytes (basal, suprabasal)** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Basal keratinocytes in PKP1 specificity record. Label check only.

## HOS.MEL.pigment_producing@skn

Melanocyte

**Countermarkers under review** — PTPRC, PECAM1, DCN, KRT14. No unconditional exclusion.

- **melanocytes** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · anchor · HPA v26 label Melanocytes in ABCB5 specificity record. Label check only.

## HOS.HEP.periportal_gluconeogenic@liv

Periportal hepatocyte

**Positive marker follow-up**

Direct spatial support. Aizarani Extended Data Fig. 3g shows periportal MTHFS and GATM by immunostaining. Cite this as zonation evidence. Gluconeogenic flux remains unmeasured. MacParland Cluster 5 row 559 supports MTHFS (+0.871). The [live donor spatial atlas](https://pmc.ncbi.nlm.nih.gov/articles/PMC13216088/) reports pericentral PCK2, limiting generalization to the whole pathway.

**Countermarkers under review** — PTPRC, PECAM1, GLUL, KRT19. No unconditional exclusion.

- **Cluster 5 hepatocytes (most periportal)** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 5 · MOESM4 r1 — PTPRC r2241 -1.608, adj P 2.148e-54 / PECAM1 r1440 -0.4404, adj P 6.638e-22 / GLUL r2037 -1.114, adj P 1.334e-35
- **Cluster 5 hepatocytes** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · candidate · Cluster 5 · MOESM4 r1 — PTPRC r2241 -1.608, adj P 2.148e-54 / PECAM1 r1440 -0.4404, adj P 6.638e-22 / GLUL r2037 -1.114, adj P 1.334e-35
- **periportal hepatocyte modules 1 and 3** · [Aizarani 2019](https://pubmed.ncbi.nlm.nih.gov/31292543/) · candidate · See zonation or EPCAM sorting evidence above. Module membership and sorted populations are separate claims.

## HOS.HEP.pericentral_xenobiotic@liv

Pericentral hepatocyte

**Positive marker follow-up**

Direction conflict. MacParland MOESM4 Cluster 3 row 2308 reports CYP3A4 at −2.221 on the published log2 scale. The article associates CYP3A4 with cluster 15. [Independent human liver imaging, Fig. 3F](https://pmc.ncbi.nlm.nih.gov/articles/PMC11137285/) shows zone 3 protein extending into zone 2. Use a zonal gradient and preserve the cluster discrepancy.

**Countermarkers under review** — PTPRC, PECAM1, PCK1, KRT19. No unconditional exclusion.

- **Cluster 3 hepatocytes (most central venous)** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · anchor · Cluster 3 · MOESM4 r1 — PTPRC r2051 -1.804, adj P 5.961e-111 / PECAM1 r592 -0.5236, adj P 7.235e-43 / PCK1 r589 -0.5227, adj P 0
- **Cluster 3 hepatocytes** · [MacParland 2018](https://pubmed.ncbi.nlm.nih.gov/30348985/) · candidate · Cluster 3 · MOESM4 r1 — PTPRC r2051 -1.804, adj P 5.961e-111 / PECAM1 r592 -0.5236, adj P 7.235e-43 / PCK1 r589 -0.5227, adj P 0
- **central/midzonal hepatocyte modules 24, 33 and 34** · [Aizarani 2019](https://pubmed.ncbi.nlm.nih.gov/31292543/) · candidate · See zonation or EPCAM sorting evidence above. Module membership and sorted populations are separate claims.

## HOS.CHO.bipotent_progenitor@liv

Hepatic progenitor (EPCAM+ TROP2int)

**Positive marker follow-up**

Ductal context. Aizarani Extended Data Fig. 7a provides context for TM4SF4, CLDN1, WWTR1 and ANXA4. The text discusses PROX1 in early liver specification. Keep bipotency tied to the original functional evidence for the sorted population. These transcripts alone cannot establish it.

**Countermarkers under review** — PTPRC, PECAM1, DCN, CFTR. No unconditional exclusion.

- **EPCAM+ TROP2int bipotent progenitor** · [Aizarani 2019](https://pubmed.ncbi.nlm.nih.gov/31292543/) · anchor · See zonation or EPCAM sorting evidence above. Module membership and sorted populations are separate claims.

## HOS.BAS.airway_stem_basal@lng

Airway basal cell

**Positive marker follow-up**

Shared support. Travaglini MOESM6 lists ALOX15 in proximal, differentiating and proliferating basal cells (clusters 5, 6 and 7, rows 77, 268 and 583) and ciliated cells (cluster 2, row 550). HPA v26 also groups basal and ciliated cells. Stem capacity remains unverified. Countermarker conflict. HLCA Table 6 row 10 lists KRT17 in Basal resting with low-expression and non-uniqueness caveats. Do not veto basal identity on KRT17.

[PMID 33208946](https://pubmed.ncbi.nlm.nih.gov/33208946/)

**Countermarkers under review** — PTPRC, PECAM1, DCN, KRT17. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r2 Basal resting · T6 countermarker overlap KRT17 r10 (Basal resting (poss. lowly expressed, non-unique) vs Airway epithelium), TP63 r11 (Basal resting (poss. lowly expressed, non-unique) vs Airway epithelium)
- **Basal** · [Travaglini 2020](https://pubmed.ncbi.nlm.nih.gov/33208946/) · anchor · Cluster 4 · MOESM6 r1 — DCN r364 +0.36, adj P 1.718e-23 / KRT17 r3 +2.86, adj P 0
- **Basal resting** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · candidate · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **respiratory basal cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Respiratory basal cells in SERPINB3 specificity record. Label check only.

## HOS.SEC.club_secretory@lng

Club cell

**Countermarkers under review** — PTPRC, PECAM1, DCN, MUC5AC. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r8 Club (non-nasal) · T6 CYP2F1 r9 (Club (non-nasal) (poss. lowly expressed, non-unique) vs Airway epithelium), SCGB3A1 r10 (Club (non-nasal) (poss. lowly expressed, non-unique) vs Airway epithelium), BPIFB1 r11 (Club (non-nasal) (poss. lowly expressed, non-unique) vs Airway epithelium)
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r9 Club (nasal) · T6 no shared panel entry
- **SCGB1A1+ secretory** · [Habermann 2020](https://pubmed.ncbi.nlm.nih.gov/32832598/) · anchor · Article distinguishes SCGB1A1 secretory cells and KRT5−/KRT17+ disease-associated epithelium.
- **Club** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · candidate · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **Club** · [Travaglini 2020](https://pubmed.ncbi.nlm.nih.gov/33208946/) · candidate · Cluster 1 · MOESM6 r1
- **respiratory secretory cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Respiratory secretory cells in BPIFB1 specificity record. Label check only.

## HOS.SEC.goblet_mucus_secretory@lng

Goblet cell

**Countermarkers under review** — PTPRC, PECAM1, DCN, FOXJ1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r10 Goblet (nasal) · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r11 Goblet (bronchial) · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r12 Goblet (subsegmental) · T6 no shared panel entry
- **Goblet** · [Travaglini 2020](https://pubmed.ncbi.nlm.nih.gov/33208946/) · anchor · Cluster 8 · MOESM6 r1
- **Goblet** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · candidate · See HLCA rows here. Disease labels outside Table 5 remain unresolved.

## HOS.AT0.alveolar_transitional_secretory@lng

AT0 / pre-TB secretory cell

**Positive marker follow-up**

Direct for SFTA2. HLCA Table 6 rows 9–11 specify SFTPB, SCGB3A2 and SFTA2 for AT0 versus airway epithelium. The pre-TB secretory column instead lists SFTPB, RNASE1 and SFTA1P. Parent support. HPA v26 groups NAPSA, SFTA2, SFTPD, ABCA3 and SDR16C5 with transitional alveolar cells and AT2. Preserve the Sikkema distinction between AT0 and pre-TB secretory cells, including SFTPC and SCGB3A1 context. These five genes cannot resolve that boundary alone.

**Countermarkers under review** — PTPRC, PECAM1, DCN, AGER. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r13 AT0 · T6 SFTPB r9 (AT0 vs Airway epithelium), SCGB3A2 r10 (AT0 vs Airway epithelium), SFTA2 r11 (AT0 vs Airway epithelium)
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r14 pre-TB secretory (comparator) · T6 SFTPB r9 (pre-TB secretory (poss. lowly expressed, non-unique) vs Airway epithelium)
- **AT0** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · anchor · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **pre-TB secretory** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · comparator · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **transitional alveolar cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Transitional alveolar cells in NAPSA specificity record. Label check only.

## HOS.CIL.mucociliary_clearance@lng

Multiciliated cell

**Countermarkers under review** — PTPRC, PECAM1, DCN, KRT5. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r6 Multiciliated (nasal) · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r7 Multiciliated (non-nasal) · T6 RSPH1 r9 (Multiciliated (non-nasal) (poss. lowly expressed, non-unique) vs Airway epithelium), C20orf85 r10 (Multiciliated (non-nasal) (poss. lowly expressed, non-unique) vs Airway epithelium)
- **Multiciliated** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · anchor · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **Ciliated** · [Travaglini 2020](https://pubmed.ncbi.nlm.nih.gov/33208946/) · candidate · Cluster 2 · MOESM6 r1
- **respiratory ciliated cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Respiratory ciliated cells in CAPS specificity record. Label check only.

## HOS.ABB.aberrant_basaloid@lng

Aberrant basaloid cell (KRT5-/KRT17+)

**Countermarkers under review** — PTPRC, PECAM1, KRT5, SFTPC. No unconditional exclusion.

- **KRT5-/KRT17+** · [Habermann 2020](https://pubmed.ncbi.nlm.nih.gov/32832598/) · anchor · Article distinguishes SCGB1A1 secretory cells and KRT5−/KRT17+ disease-associated epithelium.
- **KRT5-KRT17+ epithelial** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · candidate · Article uses KRT5−KRT17+ epithelial in disease. This is outside the core Table 5 hierarchy.

## HOS.ION.cftr_ion_transport@lng

Pulmonary ionocyte

**Positive marker follow-up**

Atlas support. HPA v26 reports respiratory ionocyte enrichment for CLDN25, KCNH1 and LY6L and group enrichment for ASCL3, CLCNKB, FOXI2 and DMRT2. Preserve FOXI2 and FOXI1 as separate symbols. Group enrichment has lower specificity. Travaglini MOESM6 cluster 11 lists ASCL3, CLCNKB, CLDN25 and DMRT2 in rows 7, 9, 13 and 17. HLCA Table 6 row 8 also lists CLCNKB. HLCA may reuse component cohorts.

[PMID 33208946](https://pubmed.ncbi.nlm.nih.gov/33208946/)

**Countermarkers under review** — PTPRC, PECAM1, DCN, SFTPC. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r15 Ionocyte · T6 CLCNKB r8 (Ionocyte vs Epithelial)
- **Ionocyte** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · anchor · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **Ionocyte** · [Travaglini 2020](https://pubmed.ncbi.nlm.nih.gov/33208946/) · candidate · Cluster 11 · MOESM6 r1
- **respiratory ionocytes** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Respiratory ionocytes in KCNH1 specificity record. Label check only.

## HOS.TUF.chemosensory@lng

Airway tuft cell

**Positive marker follow-up**

Atlas support. HPA v26 reports tuft-cell enrichment for POU2F3, TRPM5, SH2D6, AVIL and IL17RB. HPGDS is group enriched with mast and Hofbauer cells. Check epithelial identity before interpreting HPGDS. HLCA Table 6 names DAB1 at the tuft level. Preserve the distinction between the atlas panels.

**Countermarkers under review** — PTPRC, PECAM1, DCN, FOXI1. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r16 Tuft · T6 no shared panel entry
- **Tuft** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · anchor · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
- **tuft cells** · [Karlsson 2021 (HPA single cell type)](https://pubmed.ncbi.nlm.nih.gov/34321199/) · candidate · HPA v26 label Tuft cells in IL17RB specificity record. Label check only.

## HOS.SMG.serous_antimicrobial@lng

Submucosal gland serous cell

**Positive marker follow-up**

Inconclusive. Travaglini MOESM6 cluster 10 Serous row 110 reports HP at +1.13 average log fold change with adjusted P = 0.254. Prefer LYZ, LTF and BPIFB1 (rows 3, 8 and 31) for the published serous profile. HPA v26 hepatocyte enrichment further limits HP specificity. HLCA separates nasal and bronchial SMG serous populations. Neither Table 6 column lists HP.

[PMID 33208946](https://pubmed.ncbi.nlm.nih.gov/33208946/)

**Countermarkers under review** — PTPRC, PECAM1, DCN, ALB. No unconditional exclusion.

- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r18 SMG serous (nasal) · T6 no shared panel entry
- [HLCA](https://pubmed.ncbi.nlm.nih.gov/37291214/) T5 r19 SMG serous (bronchial) · T6 no shared panel entry
- **Serous** · [Travaglini 2020](https://pubmed.ncbi.nlm.nih.gov/33208946/) · anchor · Cluster 10 · MOESM6 r1
- **SMG serous** · [Sikkema 2023](https://pubmed.ncbi.nlm.nih.gov/37291214/) · candidate · See HLCA rows here. Disease labels outside Table 5 remain unresolved.
