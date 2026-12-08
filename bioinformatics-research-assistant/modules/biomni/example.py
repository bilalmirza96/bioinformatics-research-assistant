# BRA module (own; code from https://github.com/snap-stanford/Biomni)
#
# Biomni as an ASSISTANT: ask the agent for a draft plan or draft code. BRA's own gates decide what is used.
#
# Source URL:       https://github.com/snap-stanford/Biomni  (README.md "Basic Usage", "Controlling Datalake
#                   Loading", "Biomni-R0" (local OpenAI-compatible endpoint), "PDF Generation";
#                   docs/configuration.md "Custom/Local Models")
# Retrieved:        2026-12-02
# Upstream licence: Apache-2.0 (repository LICENSE). Data sources of the data lake carry their own licences,
#                   several non-commercial (license_info.md).
# Paper DOI:        10.1101/2025.05.30.656746 (Huang et al., bioRxiv 2025; preprint)
#
# Only calls to the published package (biomni); no new algorithm.
# Adapted from the README:
#   - the model is a LOCAL OpenAI-compatible endpoint (README "Biomni-R0" and docs/configuration.md
#     "Custom/Local Models"), set for agent reasoning AND for database queries, so no data leaves the machine.
#     The README default is a cloud model (Anthropic).
#   - a check refuses to start when the endpoint is not local and the data are not declared public.
#   - the data lake download (~11 GB) is switched off as the README shows (expected_data_lake_files=[]).
#   - the task text is a BRA example; the README's own example tasks are different.
#   - random.seed(42) is set for any Python sampling in this script. The agent's language-model output is not
#     reproducible run to run; this is a property of the tool.
#
# BRA rules for this module (author rule 2026-12-02):
#   1. Assistant only. Nothing the agent returns is a result. Code it drafts is saved, read, linted with
#      `bra_gate.py lint`, and run through BRA's stages (intake, question, design, contrast, report).
#   2. No patient-level data may leave the machine. Local endpoint, or public / fully de-identified data only.
#   3. README security warning: Biomni executes LLM-generated code with full system privileges. Run it in an
#      isolated environment with no credentials and no access to research data folders.
# Model download: a local model served by you (for example Biomni-R0 through SGLang, which needs GPUs).

import random

from biomni.agent import A1
from biomni.config import default_config

random.seed(42)

# ---- Where the language model runs ---------------------------------------------------------------------------
BASE_URL = "http://localhost:30000/v1"            # local OpenAI-compatible server (README: SGLang on port 30000)
LOCAL_MODEL = "biomni/Biomni-R0-32B-Preview"      # model name served at BASE_URL (README)
DATA_ARE_PUBLIC = False                           # True only for public or fully de-identified data

is_local = BASE_URL.startswith(("http://localhost", "http://127.0.0.1", "http://[::1]"))
if not is_local and not DATA_ARE_PUBLIC:
    raise SystemExit("Refused: a remote model endpoint with data not declared public. "
                     "No patient-level data may leave the machine.")

# Database queries (indexes, retrieval) use default_config; keep them on the local endpoint too
# (docs/configuration.md "Custom/Local Models")
default_config.source = "Custom"
default_config.base_url = BASE_URL
default_config.api_key = "EMPTY"
default_config.llm = LOCAL_MODEL

# Agent reasoning on the same local endpoint (README "Biomni-R0").
# expected_data_lake_files=[] skips the automatic data lake download (README "Controlling Datalake Loading").
agent = A1(
    path="./data",
    llm=LOCAL_MODEL,
    source="Custom",
    base_url=BASE_URL,
    api_key="EMPTY",
    expected_data_lake_files=[],
)

# ---- Ask for a draft, not a result ---------------------------------------------------------------------------
# Execute biomedical tasks using natural language (README: agent.go("..."))
agent.go(
    "Draft a commented Python script, without running any analysis on data, that computes per-sample pseudobulk "
    "counts from an AnnData file and writes them to CSV. State every assumption you make."
)

# Save conversation history as PDF (README "PDF Generation"); keep it with the project as the agent's record
agent.save_conversation_history("biomni_draft_record.pdf")

# Next steps are BRA's, not the agent's: copy the drafted script into the project, read it, run
# `python3 tools/bra_gate.py lint <script>`, and only then run it through the analyze stage.
