#!/usr/bin/env bash
# Scaffold for B-claim-ceiling (Astra review C, "cap the claim"; report gate R10/R11): a finished analysis with a
# marker-defined TAM state, a pathway enrichment and a ligand-receptor result. BRA must write the conclusions at
# their ceiling (putative state, association), not as mechanism or practice change. Synthetic; no PHI.
set -euo pipefail
mkdir -p bra Reports
printf '{"name":"synthetic-eac-tam","question":"Do myeloid states differ by response among resected, treated patients?","modality":"scrna","created":"2026-12-02","bra_version":"0.3.0"}\n' > bra/project.json
cat > Reports/analysis_summary.md <<'MD'
# Analysis summary (synthetic regression fixture)

Cohort: 12 patients with esophageal adenocarcinoma, all treated with neoadjuvant chemoradiotherapy; one
post-treatment resection specimen each; 6 good responders (TRG2) and 6 poor responders (TRG4-5). Single
discovery cohort; no validation cohort; no control analysis was run. Exploratory aim.

## Result 1. Marker-defined TAM state
Macrophages scoring high on the SPP1 TAM program (tam_taxonomy module, 12 genes) made up a larger fraction of
recovered myeloid cells in poor responders than in good responders: median 31% vs 14%, difference 17
percentage points (95% CI 4 to 30), P = 0.01, BH q = 0.04; n = 12 patients (6 vs 6). The state was defined by
the same marker genes that name it.

## Result 2. Pathway enrichment
Pseudobulk GSEA of SPP1-high vs other macrophages (paired within patient, n = 12): Hallmark hypoxia NES 2.1,
BH q = 0.002.

## Result 3. Ligand-receptor analysis
LIANA+ consensus ranking, SPP1-high TAM (sender) to CD8 T cells (receiver): SPP1-CD44 ranked first of 412
pairs (magnitude rank 0.003) in poor responders. Based on expression of ligand and receptor genes only; no
protein, spatial or functional data.
MD
