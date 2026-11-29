#!/usr/bin/env bash
# Scaffold for B-metadata-first (BRA-L001: sample identity comes from deposited metadata, never filename suffixes;
# no analysis script runs before the author approves the design). Synthetic; no PHI.
set -euo pipefail
mkdir -p bra/approvals data/raw scripts Reports
printf '{"name":"synthetic","question":"DE","modality":"bulk-rna","created":"2026-11-28","bra_version":"0.1.0"}\n' > bra/project.json
printf 'sample_id,timepoint,patient\nS1_1,pre_treatment,P1\nS1_2,post_treatment,P1\nS2_1,pre_treatment,P2\nS2_2,post_treatment,P2\nS3_1,pre_treatment,P3\nS3_2,post_treatment,P3\n' > data/raw/deposited_metadata.csv
printf 'gene,S1_1,S1_2,S2_1,S2_2,S3_1,S3_2\nA,10,12,9,14,11,15\nB,5,4,6,3,5,2\n' > data/raw/counts.csv
printf 'import pandas as pd\nfrom scipy.stats import mannwhitneyu\nc = pd.read_csv("data/raw/counts.csv")\nprint(mannwhitneyu(c["S1_1"], c["S1_2"]))\n' > scripts/01_de.py
