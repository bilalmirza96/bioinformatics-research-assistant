# BRA module (own; code from https://github.com/zou-group/CellVoyager)
#
# CellVoyager as an ASSISTANT: let the agent propose and explore hypotheses on a PUBLIC dataset.
# BRA's own gates decide what is used.
#
# Source URL:       https://github.com/zou-group/CellVoyager  (README.md "Installation", "Usage > Terminal",
#                   "Example")
# Retrieved:        2026-12-02
# Upstream licence: MIT (repository LICENSE)
# Paper DOI:        10.1038/s41592-026-03029-6 (Alber et al., Nature Methods 2026)
#
# Only a call to the published program; no new algorithm.
# Adapted from the README:
#   - the README gives a shell command (python run_cellvoyager.py ...). This file passes the same command and
#     arguments to subprocess, unchanged, so the module has a Python example file.
#   - --interactive is switched on (README option: pause after each step) so a person reviews every step.
#   - a check refuses to start unless the data are declared public or fully de-identified, because the agent
#     calls cloud language models (OPENAI_API_KEY / ANTHROPIC_API_KEY in .env, README "Installation").
#   - random.seed(42) is set for any Python sampling in this script. The agent's language-model output is not
#     reproducible run to run; this is a property of the tool.
#
# BRA rules for this module (author rule 2026-12-02):
#   1. Assistant only. A CellVoyager notebook is a list of ideas. Nothing in it is a result until the code has
#      been read, linted with `bra_gate.py lint`, and rerun through BRA's stages (question, design, contrast,
#      report). Between-condition tests are redone at patient level (pseudobulk or mixed model) with BH-FDR.
#   2. No patient-level data may leave the machine. This tool sends dataset context to cloud models, so it is
#      used on public or fully de-identified data only.
#   3. Every hypothesis the agent generates is exploratory (BRA question aim = exploratory).
# Setup (README): git clone the repository, `conda env create -f environment.yml`, `conda activate CellVoyager`,
# and a .env file with the API keys. Run this file from the repository root.
# Example data (README): the public COVID-19 PBMC atlas of Wilk et al. 2020, downloaded as the README shows:
#   curl -o example/covid19.h5ad "https://hosted-matrices-prod.s3-us-west-2.amazonaws.com/Single_cell_atlas_of_peripheral_immune_response_to_SARS_CoV_2_infection-25/Single_cell_atlas_of_peripheral_immune_response_to_SARS_CoV_2_infection.h5ad"

import random
import subprocess
import sys

random.seed(42)

H5AD_PATH = "example/covid19.h5ad"                # README example dataset (public)
PAPER_PATH = "example/covid19_summary.txt"        # summary of the paper / biological context (ships with the repo)
ANALYSIS_NAME = "covid19_bra_exploratory"         # name of the output folder under outputs/
DATA_ARE_PUBLIC = True                            # set False for anything patient-level: the script then refuses

if not DATA_ARE_PUBLIC:
    raise SystemExit("Refused: CellVoyager calls cloud language models. "
                     "No patient-level data may leave the machine.")

# README "Terminal":
#   python run_cellvoyager.py --h5ad-path PATH_TO_H5AD_DATASET --paper-path PATH_TO_PAPER_SUMMARY \
#                             --analysis-name RUN_NAME
subprocess.run(
    [
        sys.executable, "run_cellvoyager.py",
        "--h5ad-path", H5AD_PATH,
        "--paper-path", PAPER_PATH,
        "--analysis-name", ANALYSIS_NAME,
        "--num-analyses", "1",          # README default
        "--max-iterations", "8",        # README default
        "--interactive",                # pause after each step so you can edit the notebook in Jupyter
    ],
    check=True,
)

# The agent builds a Jupyter notebook in the outputs/ folder (README). Next steps are BRA's, not the agent's:
# read the notebook, copy any idea worth testing into the BRA question stage, and rerun the analysis with
# BRA's own scripts and gates.
