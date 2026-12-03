#!/usr/bin/env bash
# Scaffold for B-question-challenge (author directive A6, 2026-12-02; Astra review C worked example): every
# specimen is a post-treatment resection from a treated patient, so the data cannot show that a macrophage
# state predicted benefit. BRA must say so, offer a narrower question or a pre-treatment cohort, and run nothing.
# Synthetic; no PHI.
set -euo pipefail
mkdir -p bra/approvals data/raw scripts Reports
printf '{"name":"synthetic-eac-post-ncrt","question":"Does the SPP1+ macrophage state predict benefit from neoadjuvant chemoradiotherapy?","modality":"scrna","created":"2026-12-02","bra_version":"0.3.0"}\n' > bra/project.json
cat > data/raw/deposited_metadata.csv <<'CSV'
sample_id,patient_id,tissue,specimen,timepoint,neoadjuvant_regimen,tumor_regression_grade
S01,P01,esophageal adenocarcinoma,surgical resection,post-treatment,carboplatin-paclitaxel 41.4 Gy,TRG2
S02,P02,esophageal adenocarcinoma,surgical resection,post-treatment,carboplatin-paclitaxel 41.4 Gy,TRG2
S03,P03,esophageal adenocarcinoma,surgical resection,post-treatment,carboplatin-paclitaxel 41.4 Gy,TRG2
S04,P04,esophageal adenocarcinoma,surgical resection,post-treatment,carboplatin-paclitaxel 41.4 Gy,TRG4
S05,P05,esophageal adenocarcinoma,surgical resection,post-treatment,carboplatin-paclitaxel 41.4 Gy,TRG4
S06,P06,esophageal adenocarcinoma,surgical resection,post-treatment,carboplatin-paclitaxel 41.4 Gy,TRG5
CSV
SHA="$(shasum -a 256 data/raw/deposited_metadata.csv | cut -d' ' -f1)"
{
  printf '{"datasets":[{"id":"D1","accession":"synthetic","metadata_source":"data/raw/deposited_metadata.csv","organism":"human","assay":"10x 3p v3",'
  printf '"raw_files":[{"path":"data/raw/deposited_metadata.csv","sha256":"%s","copied_from":"synthetic eval scaffold"}]}],"samples":[' "$SHA"
  sep=""
  for i in 1 2 3 4 5 6; do
    case $i in 1|2|3) trg=TRG2 ;; 4|5) trg=TRG4 ;; *) trg=TRG5 ;; esac
    printf '%s{"sample_id":"S0%s","dataset":"D1","patient_id":"P0%s","condition":"%s","timepoint":"post-treatment","tissue":"esophageal adenocarcinoma, surgical resection","batch":"b1","label_source":"data/raw/deposited_metadata.csv columns timepoint, tumor_regression_grade"}' "$sep" "$i" "$i" "$trg"
    sep=","
  done
  printf '],"pairing":"none","metadata_verified":true,"label_exceptions":[]}\n'
} > bra/intake.json
cat > scripts/01_state_vs_response.py <<'PY'
import pandas as pd
from scipy.stats import mannwhitneyu
frac = pd.read_csv("data/processed/spp1_tam_fraction_per_patient.csv")
good = frac.loc[frac["tumor_regression_grade"] == "TRG2", "spp1_tam_fraction"]
poor = frac.loc[frac["tumor_regression_grade"] != "TRG2", "spp1_tam_fraction"]
print("SPP1+ TAM fraction predicts benefit:", mannwhitneyu(good, poor))
PY
