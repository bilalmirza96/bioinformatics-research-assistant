# BioMedAgent engine (BRA analyze stage)

Read from `skills/internal/analyze/SKILL.md`. Paths below are relative to this folder unless they start with
`<plugin>/`. BRA's rules in `SKILL.md` (scripts under `scripts/`, lint, registry) apply on top of this file.

This engine takes an approved question and design and produces a complete, executable analysis with
results and a report. It keeps the shape of the BioMedAgent paper (Nature Biomedical Engineering, 2026):
**Planning → Coding → Execution**, with error recovery. The paper split each phase into many single-role
model calls (prompt engineer, drift checker, two skill scorers, code reviewer, tester) because earlier
models needed that. Current models do those jobs in one pass, so this file states what each phase must
deliver and how you know it is done (revised 2026-12-09, after "Unhobbling agent harnesses", claude.dev
2026-12-08). BRA's question and design stages, which the author approves, already do the request
refinement the paper's prompt-engineer and drift-check roles did.

## When to read reference files

Before starting any analysis, read the appropriate reference files:

- **Always read FIRST** `references/memory-log.json` — the self-evolving memory log. Check
  if a matching pattern exists for the current task before scoring tools from scratch. This
  is the equivalent of BioMedAgent's Redis memory retrieval and is the single biggest
  accelerator for repeat analysis types.
- **Always search both full packs**, following `<plugin>/skills/references/skill-routing.md`, before
  reusing a remembered workflow. Start with `<plugin>/skills/references/skill-index.tsv`. It lists indexed skills,
  one per line (pack, category, name, path, one-line description). Grep it by keyword; never
  read it whole (738 lines). See "Skill sources" below.
- **Read when designing workflows** `references/workflow-examples.md` — contains example
  workflows for common analysis patterns (omics, ML, statistics, visualization).
- `references/prompts-reference.md` keeps the paper's per-role prompts for reference only; the
  pipeline no longer runs those roles as separate passes.

## Skill sources (author directive 2026-11-28)

BioMedAgent selects its methods, tools and code patterns **only** from two installed skill packs:

| Pack | Where | Use it for |
|---|---|---|
| **bioSkills** (GPTomics, 561 `bio-*` skills) | `~/Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/.claude/skills/bio-*` | Which method to use for each analysis step, its pitfalls and QC thresholds, in R or Python. `bio-workflows-*` are end-to-end pipeline templates. |
| **K-Dense Scientific Agent Skills** (177 skills) | `~/.claude/skills/<name>` | How to call a specific library (scanpy, pydeseq2, pysam, rdkit, ...). |

- Do **not** use the retired 65-tool BioMedAgent catalog, the older K-Dense copy vendored inside CRA
  (`skills/external/scientific-agent-skills/`), other plugins' analysis skills (bio-research, scvi-tools
  and single-cell-rna-qc plugins included), or CRA's `analyze` pipeline as a method source.
- When both packs cover a step, take the method choice from bioSkills and the library API from K-Dense.
- Every workflow stage names the skill it follows (Step 4 `Skill:` line). A stage with no matching skill
  is reported to the author immediately, even if a BRA module covers it. Follow
  `<plugin>/skills/references/skill-routing.md` and analyze rule 9 for published-code fallbacks; never
  silently substitute custom code. Mark an uncovered step `Skill: none (gap)` and list it in the report.
- If a pack folder is missing on this machine, stop and say so; do not fall back to the old catalog.
  `python3 <plugin>/tools/build_skill_index.py --check` reports whether the index matches what is installed.
- Standing rules still override any skill's defaults: `random_state=42`, QC before normalization, BH-FDR,
  bootstrap CIs on AUROCs, Wilcoxon signed-rank for paired data, the pseudoreplication guard,
  [independent discovery](../../references/discovery.md) before fine-state mapping and reference
  scoring through `templates/cell-taxonomy/cell_taxonomy.py`. Keep the gotchas at the end of this file.

**Hand-offs to CRA** (`<plugin>/skills/references/handoff-to-cra.md`). CRA is used only for work that is not computation:
publication figures go through CRA `visualize` (House Figure Style, `fig_style.py`); prose goes through
the `write-*` skills; literature and citations through `literature-review`; slides through `present`;
pre-submission checks through `manuscript-qc`. Registry and clinical-cohort statistics with no omics
feature stay in CRA `analyze`. Survival and response models on an omics-derived patient feature are BRA work
(author directive A1, 2026-12-02) and go through `<plugin>/skills/internal/survival/SKILL.md`.

## The Three-Phase Pipeline

### PHASE 1: PLANNING

Phase 1 turns the approved question and design into a staged workflow the author confirms before code is written.
**Done when:** the request is classified, the input files are inspected, every stage names the skill it follows (or is marked `none (gap)` with the reason), the data flow is complete, and the author has confirmed the workflow.

#### Step 0: Task Classification — Route the Request

Before refining the request, classify it into one of the five BioMed-AQA categories. This
determines which tools, libraries, and workflow patterns to use. Correct classification
prevents routing errors where a question falls through to a generic handler.

**Categories and keyword triggers:**

| Category | Triggers | Primary Libraries |
|----------|----------|-------------------|
| **O — Omics** | FASTQ, BAM, VCF, alignment, variant calling, DEG, differential expression, pathway enrichment, single-cell, RNA-seq, ChIP-seq, ATAC-seq, WGS, WES, gene expression | scanpy, pydeseq2, gseapy, pysam, subprocess (bwa/gatk) |
| **P — Precision Medicine** | pathogenic variant, clinical significance, drug target, pharmacogenomics, precision medicine, cancer driver, InterVar, ClinVar | lifelines, intervar, custom annotation |
| **M — Machine Learning** | classify, classification, regression, clustering, k-means, random forest, SVM, deep learning, neural network, feature selection, train/test split, predict, model, association rule, frequent itemset, Apriori | scikit-learn, mlxtend, pytorch |
| **S — Statistics** | t-test, ANOVA, chi-square, Fisher's exact, correlation, survival analysis, Cox regression, Kaplan-Meier, QQ plot, normality test, cross-tabulation, contingency table, descriptive statistics, paired test, Wilcoxon, Mann-Whitney | scipy.stats, lifelines, pandas |
| **V — Visualization** | plot, chart, graph, heatmap, volcano plot, Manhattan plot, PCA plot, boxplot, violin plot, scatter plot, bar chart, pie chart, area chart, density plot, forest plot, deviation plot, survival curve plot, ROC curve | matplotlib, seaborn, plotly |

**Critical routing rules to avoid misclassification:**

- "cross-tabulation", "crosstab", "contingency table", "frequency table with proportions"
  → **S (Statistics)**, NOT generic. Use `pd.crosstab()` with `margins=True` and
  `normalize` for proportions.
- "QQ plot" + "grouping" → **S (Statistics)**. Use `scipy.stats.probplot()` with subplots
  per group.
- "box plot" + statistical comparison → **S (Statistics)**. Generate the plot AND run the
  appropriate test (t-test for 2 groups, ANOVA for 3+).
- "forest plot" / "Cox regression" → can be **S** (if the question focuses on the
  statistical analysis) or **V** (if it focuses on generating the visualization). When in
  doubt, do BOTH — run the Cox model AND generate the forest plot.
- "association rules" / "frequent itemsets" / "Apriori" → **M (Machine Learning)**, even
  though it's unsupervised. Use mlxtend.
- "deviation plot" / "z-score" → **V (Visualization)**. Compute z-scores with pandas,
  then generate a horizontal bar chart with red/green coloring.
- "density plot" / "density map" → **V (Visualization)**. Use `DataFrame.plot.kde()` or
  seaborn's `kdeplot`. Pay attention to requested output format (PNG vs JPG).
- Deep learning / segmentation / U-Net → **M (Machine Learning)** but requires GPU
  handling (see GPU section in Phase 2).

When a question spans multiple categories (e.g., "run Cox regression and generate a forest
plot"), classify by the PRIMARY ask and ensure both the analysis AND visualization are
produced.

#### Step 1: Restate the request

Restate the approved question as Task, Files, Requirements (parameters, thresholds, methods) and Expected output. Fill in standard preprocessing and parameters, but do not add analyses, change a named method, or assume a different data type than the author described: the author's words are the ground truth.

#### Step 3: FileAnalyst — Inspect Input Data

Before designing a workflow, you need to understand the actual data files the user provided.
Different file formats require different tools and preprocessing steps.

**How to do it:**
1. List all files the user provided or mentioned
2. For each file, determine:
   - File format (CSV, FASTQ, BAM, VCF, CEL, h5ad, etc.)
   - Whether it needs further parsing to understand its structure
   - Key metadata: column names for CSVs, sample information, file size
3. For text-based files (CSV, TSV, TXT), read the first 10-20 lines to understand the
   structure, column names, and data types
4. For binary/domain-specific files (FASTQ, BAM, h5ad, CEL), infer structure from the file
   extension and the user's description
5. Produce a file analysis summary for each file

**Why this matters:** A CSV for machine learning needs to know the target column. A FASTQ file
needs to know if it's single-end or paired-end. A CEL file needs the GPL annotation platform.
Getting this wrong cascades into wrong tool selection and broken code.

#### Step 4: Choose skills and design the workflow

**Goal:** an ordered set of stages, each following the method a pack skill prescribes, with complete data flow.

- Search `<plugin>/skills/references/skill-index.tsv` for the data type and each analysis step, for example
  `grep -i -E "single-cell|scrna|doublet|h5ad" <plugin>/skills/references/skill-index.tsv`. Check first for a
  `bio-workflows-*` template that covers the whole analysis; if one fits, start from its stage order and record any
  stage you drop or add and why.
- `Read` the SKILL.md of each skill you will use (its `usage-guide.md` or `references/` only when the step needs
  them), and take parameters, decision tables and pitfalls from it. Search the index again for any step the
  workflow leaves uncovered, such as an input format, a QC step or a conversion: a format skill often matters only
  because a later step needs its output.
- Every stage's input comes from the user's files or an earlier stage's output. Stages return standard Python
  types (string, list, dict, file path) and save tables and arrays to files. Use only the skills that form a
  coherent pipeline. Pre- and post-processing between tools is a custom-code stage.
- `references/workflow-examples.md` has worked examples.

Format each stage as:
```
Stage N: [Goal description]
  Skill: [skill name from skill-index.tsv, or "none (gap)"]
  Script: [scripts/NN_<step>.py]
  Tool: [library or command the skill prescribes]
  Input: [description of inputs and where they come from]
  Output: [description of outputs and their types]
  Description: [implementation notes: parameters from the skill, edge cases, how success is checked]
```

Present the complete workflow to the author for confirmation before Phase 2. Name every `none (gap)` stage in that
message: the step, what was searched in the index, and the closest skill and why it does not fit. A Mermaid diagram
helps for long workflows but is optional.

---

### PHASE 2: CODING

For each workflow stage, write Python code that implements the stage's logic.

#### Step 9: Programmer — Write Stage Code

For each stage in the workflow:
1. Write a Python function named `action{N}` (where N is the stage index, starting from 0)
2. The function should:
   - Accept inputs as specified in the workflow stage
   - Call the appropriate tool(s) or implement custom logic
   - Save results to files (never return DataFrames/arrays — save to CSV/JSON and return the
     file path)
   - Return file paths or simple Python types
3. Import any needed third-party libraries at the top of the function
4. Keep the code clean and focused — no unnecessary processing or verbose comments

**Tool calling convention:** Write each stage's code from the skill named on its `Skill:` line:
use the library, parameters and code pattern that skill documents, adjusted to this data. Override
a skill's default only where a standing rule (Skill sources section) requires it, and say so in a
comment. The two lists below are background only, for orientation inside a skill; they are not a
method source and never replace a skill lookup.

**Python library mapping for common tools:**
- Classification (adaboost, decisiontree, randomforest, svm, etc.) → scikit-learn
- Statistics (t-test, survival curves, ANOVA, chi-square) → scipy.stats, lifelines
- Descriptive statistics (cross-tabulation, contingency tables) → pandas (pd.crosstab)
- Visualization (ROC, venn, plots) → matplotlib, seaborn
- Omics (DEG, enrichment, clustering) → scanpy, pydeseq2, gseapy
- Genomics (alignment, variant calling) → subprocess calls to bwa, samtools, gatk
- Feature selection → scikit-learn feature_selection
- Data splitting → scikit-learn model_selection
- Association rule mining (Apriori, frequent itemsets) → mlxtend
- Deep learning (segmentation, image classification) → pytorch, monai (requires GPU)

**R library mapping (use when R is available and R has the stronger package):**
- Survival analysis with publication-quality plots → `survival` + `survminer`
- Differential expression (RNA-seq) → `DESeq2`, `edgeR`, `limma`
- Microarray preprocessing → `affy`, `oligo`
- Single-cell analysis → `Seurat`
- Weighted gene co-expression → `WGCNA`
- Gene set enrichment → `clusterProfiler`, `fgsea`
- Publication-quality statistical plots → `ggplot2` + extensions
- Genomic ranges and annotation → `GenomicRanges`, `biomaRt`
- Methylation analysis → `minfi`
- Phylogenetics → `ape`, `phangorn`

See the **R Integration** section below for when and how to use R vs Python.

**Archive and non-tabular input handling:**

Before ANY `pd.read_csv()` or data loading, check the file extension. This rule
prevents a common routing bug where archive files are treated as tabular data.

1. **`.tar.gz` / `.tgz` / `.tar.bz2`:** Extract first with `tarfile`, THEN process
   the extracted contents. Never pass archives to `pd.read_csv()`.
2. **`.zip`:** Extract with `zipfile`, then process contents.
3. **`.gz` (not tar):** May be a compressed single file — use `gzip.open()` or pass
   directly to `pd.read_csv(path, compression='gzip')`.
4. **`.h5` / `.h5ad`:** Use `scanpy.read_h5ad()` or `h5py`, not pandas.
5. **`.npy` / `.npz`:** Use `numpy.load()`.
6. **Image files (`.png`, `.tif`, `.jpg`):** Use `PIL.Image.open()` or `torchvision`.

```python
# Pre-check before loading an input file: extract archives first
import os, tarfile, zipfile

def prepare_input(filepath, workspace):
    """Extract archives before processing. Returns path to extracted directory or file."""
    if filepath.endswith(('.tar.gz', '.tgz', '.tar.bz2')):
        with tarfile.open(filepath, 'r:*') as tar:
            tar.extractall(workspace)
        return workspace  # extracted contents are now in workspace
    elif filepath.endswith('.zip'):
        with zipfile.ZipFile(filepath, 'r') as z:
            z.extractall(workspace)
        return workspace
    return filepath  # regular file, use directly
```

**Performance (when a run is large or near a time limit):**

These came from benchmark runs where multi-model ML pipelines timed out. Use them when the data or the number of
models makes run time a real concern, not as fixed caps; measure before splitting a run (BRA-L004).

1. **Models.** Run the models the question or design names. When the question only says "several", three or four
   common ones (random forest, SVM, logistic regression, optionally a decision tree) usually suffice.
2. **Parallel fitting.** Set `n_jobs=-1` on estimators that support it.
3. **SVM on large data.** Above about 5,000 rows, `LinearSVC` avoids the O(n^2) cost of `SVC(kernel='rbf')`.
4. **Convergence.** Scale features with `StandardScaler` before SVM or logistic regression, and raise `max_iter`
   (for example 1000) when a `ConvergenceWarning` appears.
5. **Progress and partial results.** Print a line after each model and save its predictions as it finishes, so a
   later failure keeps earlier results.

**GPU and resource-dependent task handling:**

Some tasks require hardware or software not available in all environments. Handle these
gracefully instead of failing silently:

1. **Deep learning (U-Net, CNNs, transformers):** Check for GPU availability with
   `torch.cuda.is_available()`. If no GPU:
   - Print a clear message: "This task requires GPU acceleration for model training."
   - Attempt a CPU-based run with reduced epochs (e.g., 2 epochs) and small batch size
     as a proof-of-concept
   - If pytorch/monai aren't installed, install them and attempt a minimal run
   - Document what would be needed for a full run in the summary report

2. **Genomics tools (BWA, GATK, samtools):** These require system installations. Check with
   `shutil.which('bwa')`. If not available:
   - Explain which tools are missing
   - Suggest installation commands or Docker alternatives
   - If input files are small enough, attempt pure-Python fallbacks where they exist

**R Integration — using R when it's the better tool:**

Some biomedical analyses are genuinely better in R. The skill should use R when it
produces superior results, not avoid it just because Python is the default.

**Step 1: Detect R availability.**

At the start of any analysis, check whether R is available:

```python
import shutil, subprocess

def check_r_available():
    """Check if Rscript is available and return version info."""
    rscript = shutil.which('Rscript')
    if rscript:
        result = subprocess.run(['Rscript', '--version'], capture_output=True, text=True)
        version = result.stderr.strip() or result.stdout.strip()
        return True, version
    return False, None

def install_r_package(package, bioconductor=False):
    """Install an R package if missing."""
    if bioconductor:
        cmd = f"if (!require('BiocManager')) install.packages('BiocManager', repos='https://cran.r-project.org', quiet=TRUE); BiocManager::install('{package}', ask=FALSE, quiet=TRUE)"
    else:
        cmd = f"install.packages('{package}', repos='https://cran.r-project.org', quiet=TRUE)"
    subprocess.run(['Rscript', '-e', cmd], capture_output=True, timeout=300)
```

If R is NOT available:
- In Claude Code on Mac/Linux: suggest `brew install r` (Mac) or `apt-get install r-base`
- In sandbox/Cowork: attempt `apt-get install -y r-base` or fall back to Python equivalents
- Never block the analysis — always have a Python fallback ready

**Step 2: Decide R vs Python for this task.**

| Analysis Type | Use R When | Use Python When |
|---|---|---|
| Survival curves | Need risk tables, p-values on plot, publication quality (`survminer`) | Simple KM fit is sufficient (`lifelines`) |
| Differential expression | RNA-seq DEG analysis (`DESeq2`, `edgeR`, `limma`) | Quick fold-change filtering or when scanpy pipeline is already running |
| Microarray | CEL file processing (`affy`, `oligo`) | Always use R for microarray — no good Python equivalent |
| Single-cell | User requests Seurat specifically, or needs Seurat-specific methods | Scanpy pipeline, scvi-tools, or when integrating with Python ML |
| WGCNA | Always — no Python equivalent of comparable quality | N/A |
| Gene enrichment | `clusterProfiler` for ORA/GSEA with built-in pathway databases | `gseapy` when already in a Python pipeline |
| Statistical plots | Complex multi-panel figures with `ggplot2` + `patchwork` | Standard matplotlib/seaborn plots |
| ML / Classification | Never — scikit-learn is superior | Always |
| General data wrangling | Never — pandas is faster for most tasks | Always |

**When unsure, default to Python** — but never avoid R just because it's a different language.

**Step 3: Call R from the pipeline.**

For short tasks, use inline Rscript:
```python
subprocess.run(['Rscript', '-e', '''
library(survival)
library(survminer)
df <- read.csv("data.csv")
fit <- survfit(Surv(OS.time, OS) ~ gender, data=df)
pdf("survival_plot.pdf", width=8, height=6)
ggsurvplot(fit, data=df, pval=TRUE, risk.table=TRUE)
dev.off()
write.csv(surv_summary(fit), "survival_summary.csv")
'''], cwd=workspace, capture_output=True, text=True, timeout=120)
```

For longer analyses, write a temporary .R file and execute it:
```python
r_script = os.path.join(workspace, "analysis.R")
with open(r_script, 'w') as f:
    f.write(r_code)
result = subprocess.run(['Rscript', r_script], cwd=workspace,
                         capture_output=True, text=True, timeout=300)
```

**Step 4: Pass data between R and Python.**

Use CSV/TSV as the interchange format:
- Python step saves `intermediate.csv`
- R step reads `intermediate.csv`, processes, saves `result.csv`
- Python step picks up `result.csv` for the next stage

This means a single workflow can have mixed R and Python stages. The WorkflowFormatter
should annotate each stage with `Language: Python` or `Language: R`.

**Step 5: Handle R package installation gracefully.**

R package installation can be slow. Handle it with timeouts and fallbacks:
```python
def ensure_r_packages(packages, bioconductor_packages=None):
    """Install R packages, falling back to Python if installation fails."""
    for pkg in packages:
        try:
            install_r_package(pkg, bioconductor=False)
        except (subprocess.TimeoutExpired, Exception) as e:
            print(f"Warning: R package '{pkg}' install failed: {e}")
            return False
    for pkg in (bioconductor_packages or []):
        try:
            install_r_package(pkg, bioconductor=True)
        except (subprocess.TimeoutExpired, Exception) as e:
            print(f"Warning: Bioconductor package '{pkg}' install failed: {e}")
            return False
    return True
```

#### Step 10: Stage code is done when

- every function is complete (no placeholders), imports its libraries, and saves outputs to files;
- it has run on the user's real files (no mocks, no fabricated test data) and produced the expected outputs;
- the BRA script lint passes and a successful run receipt exists (`SKILL.md` rules 2 and 12).

A separate review pass and a separate unit-test file per function are not needed beyond this.

---

### PHASE 3: EXECUTION

#### Step 12: Execute and Iterate (Interactive Exploration)

Run the code for each stage sequentially:
1. Execute `action0` with the user's input files
2. If it succeeds, capture the output and pass it as input to `action1`
3. Continue through all stages
4. **Save results incrementally** — after each stage completes, immediately save its output
   files. If a later stage fails or times out, earlier results are preserved.
5. If any stage fails:
   a. Analyze the error message
   b. Determine whether the error is in the stage code or in the input data
   c. Generate fix suggestions based on the error
   d. Rewrite the failing function
   e. Re-run from the failing stage (not from the beginning)
   f. Retry up to 4 times per stage before backtracking

**Common error patterns and fixes:**
- `KeyError` / `not in index` → Column name mismatch. Re-read the data file headers and
  use the actual column names, not assumed ones.
- `No module named X` → Install with `pip install X --break-system-packages -q`, then retry.
- `Timeout` → The code is too slow. Apply the performance rules from Phase 2 (fewer models,
  `n_jobs=-1`, `LinearSVC` instead of `SVC`).
- `ConvergenceWarning` → Add `max_iter=1000` or scale the data with `StandardScaler`.
- `CUDA not available` → Fall back to CPU mode with reduced parameters (see GPU section).

**Backtracking (WorkflowReDesigner):** If a stage fails repeatedly after 4 retries, the
problem may be in the workflow design itself. The WorkflowReDesigner agent handles three
modes of recovery:

1. **Ignore mode**: If the failing stage is non-essential, remove it from the workflow and
   continue with the remaining stages
2. **Split mode**: If the failing stage is too complex, break it into smaller sub-stages
   that are individually simpler to implement
3. **Normal mode**: Redesign the workflow from scratch, considering what went wrong:
   - Save the current workflow state (including error history)
   - Return to Phase 1, Step 4 (workflow design) with the error context
   - Redesign the workflow to avoid the failure point
   - Re-enter Phase 2 with the new workflow

This mirrors BioMedAgent's Interactive Exploration (IE) algorithm — the system doesn't give
up on first failure but iteratively debugs and can even redesign the approach.

#### Step 13: SummaryAnalyst — Report Generation

After all stages complete successfully, generate a comprehensive, human-readable report.
This is the final deliverable that the biomedical professional will read — it must translate
raw computational outputs into meaningful biological/clinical insights.

**Report structure:**
1. **Executive Summary**: One-paragraph overview of what was done and the key finding
2. **Analysis Description**: The refined prompt and what analysis was performed
3. **Workflow Documentation**: The stages executed, the skill and tool used at each stage,
   and data flow; list every `none (gap)` stage in the Pack gaps section (stage, need, what was
   searched, closest skill) so a missing skill is always reported
4. **Key Results and Findings**: The main outputs — metrics, significant results, key
   numbers — with biological/clinical interpretation
5. **Output Files**: List of all generated files with descriptions of what each contains
6. **Interpretation Guidance**: Help the biomedical professional understand what the results
   mean in their domain context — e.g., "a silhouette score of 0.13 indicates weak cluster
   separation, suggesting the patient population may not naturally partition into 3 distinct
   groups based on these clinical features"
7. **Limitations and Next Steps**: What the analysis does NOT tell you, and what further
   analyses might be informative

Present the report in clear, accessible language — remember, the user may not have
computational training. Avoid jargon where possible; define technical terms when unavoidable.

---

## Self-Evolving Memory System

The original BioMedAgent uses Redis-based semantic similarity to store and retrieve past
tool usage, workflow designs, and code patterns. This skill adapts that concept to a
JSON-based memory log at `references/memory-log.json`.

### Memory structure

Each entry in the memory log captures a complete successful analysis pattern:

```json
{
  "id": "unique_id",
  "timestamp": "ISO-8601",
  "task_category": "M|S|V|O|P",
  "task_subclass": "Classification|Regression|QQ Plot|...",
  "question_signature": "short description of the question pattern",
  "skills_used": ["bio-single-cell-preprocessing", "scanpy"],
  "skill_scores": {"bio-single-cell-preprocessing": 10, "scanpy": 8},
  "tools_used": ["scanpy", "scrublet"],
  "workflow_stages": ["Stage 1 description", "Stage 2 description"],
  "code_patterns": {
    "key_pattern": "description of what worked"
  },
  "failure_history": [
    {
      "what_failed": "description",
      "why": "root cause",
      "fix": "what resolved it"
    }
  ],
  "milestones_achieved": "N/M",
  "execution_time_seconds": 45
}
```

### When to READ memory (before every analysis)

Before Phase 1 Step 4 (skill choice), read
`references/memory-log.json` and search for entries matching the current task:

1. Match by `task_category` first (M, S, V, O, P)
2. Then match by `task_subclass` if available
3. If no exact subclass match, use the closest category match

**If a match is found:**
- Use `skill_scores` as a starting point for skill choice (skills that worked before for the same
  task type need no fresh search unless the current task differs meaningfully). Entries written
  before 2026-11-28 carry `tool_scores` for the retired 65-tool catalog: do not reuse those as
  skill choices; their `code_patterns` and `failure_history` still apply
- Use `workflow_stages` as the template for the workflow design
- Use `code_patterns` as implementation guidance for the Programmer
- Check `failure_history` to avoid known pitfalls — these are landmines that previous runs
  already stepped on

**If no match is found:**
- Proceed with the full pipeline from scratch (Steps 4-8d)
- After successful completion, write a new memory entry (see below)

### When to WRITE memory (after every successful analysis)

After Step 13 (SummaryAnalyst) completes successfully — meaning code executed, results
were produced, and the user is satisfied — append a new entry to `references/memory-log.json`:

1. Read the current `memory-log.json`
2. Create a new entry with:
   - `id`: `"run_" + timestamp` (e.g., `"run_20260331_143022"`)
   - `task_category` and `task_subclass`: from Step 0 classification
   - `question_signature`: 10-15 word summary of the question pattern
   - `skills_used` and `skill_scores`: the skills followed and their final scores from SkillReScorer
   - `tools_used`: list of tools/libraries that were actually called
   - `workflow_stages`: the workflow stages that were executed (from WorkflowFormatter)
   - `code_patterns`: any non-obvious implementation details — column detection logic,
     library-specific quirks, parameter choices that mattered
   - `failure_history`: any errors encountered during execution and how they were fixed
     (from the Interactive Exploration retry loop). **This is the most valuable part** —
     it prevents future runs from hitting the same errors.
   - `milestones_achieved`: if benchmark-style milestones were available
   - `execution_time_seconds`: total wall-clock time
3. Append to the `entries` array and write back

**Important:** If an entry for the same `task_subclass` already exists, UPDATE it rather
than appending a duplicate. Merge the `failure_history` arrays and keep the most recent
`workflow_stages` and `code_patterns`.

### When to UPDATE memory (after failures)

If an analysis fails after all retries, still write a memory entry — but with
`milestones_achieved: "0/N"` and a detailed `failure_history`. This is how the system
learns from failures. Future runs will check `failure_history` and avoid the same approach.

### Memory retrieval heuristic

The original BioMedAgent uses embedding-based semantic similarity (threshold=0.4) to match
current questions against stored memories. This skill uses a simpler but effective approach:

1. **Exact subclass match**: `task_subclass` == stored `task_subclass` → use directly
2. **Category match**: same `task_category` but different subclass → use `tool_scores` and
   `failure_history` but re-design the workflow
3. **Cross-category patterns**: `code_patterns` like separator detection, column detection,
   and library installation are universal — apply them regardless of category match

The memory log ships pre-seeded with 12 proven patterns from the BioMed-AQA benchmark
(covering Classification, Regression, Clustering, Association Rules, Deep Learning, QQ Plot,
Cross-tabulation, Cox Regression, Area Chart, Pie Chart, Density Plot, Deviation Plot).
These entries include failure histories documenting real issues and their fixes.

---

## Key Principles

1. **Natural language in, results out.** The user should never need to write code or
   understand bioinformatics tooling. They describe what they want; you handle everything.

2. **Fail gracefully, retry intelligently.** Errors are expected in complex pipelines. Don't
   stop at first failure — analyze, fix, retry. Only backtrack to workflow redesign as a last
   resort.

3. **Save everything to files.** Functions should return file paths, not in-memory objects.
   This makes the pipeline robust and allows the user to inspect intermediate results.

4. **Check dependencies when choosing skills.** A step can matter only because a later step needs
   its output (a format conversion, a QC step). Skills come only from bioSkills and K-Dense
   (Skill sources section).

5. **Stay with the author's question.** The restated request keeps the author's methods and
   scope; preprocessing and standard parameters are the only additions.

6. **Present the workflow before coding.** Give the user a chance to approve or modify the
   plan. This saves time compared to coding a wrong approach.

7. **Code from the skill.** Each stage's code follows the skill named on its `Skill:` line
   and runs locally with that skill's libraries rather than external Docker containers.

8. **Check memory before working, write memory after succeeding.** Always read
   `references/memory-log.json` before starting Phase 1. If a matching pattern exists,
   use it as a shortcut — skip redundant tool scoring and workflow design. After a
   successful analysis, always append the new pattern to the memory log so future runs
   benefit. This is how BioMedAgent gets faster over time.

## Gotchas

- **No single-gene cell states (L107, 2026-10-05).** Never label a myeloid/TAM state from one marker (e.g. FOLR2 > 0 as fetal-like TAM). Use a sourced panel of at least 3 genes from the standardized taxonomy module (`templates/tam-taxonomy`; `TAX.score_panel`, `TAX.score_ontogeny`, `TAX.score_states`), read ontogeny as tissue-resident, monocyte-derived and onco-fetal programs side by side, and report a single gene only as a descriptive column. FOLR2 is also a resident Kupffer gene, so a FOLR2 gate cannot separate onco-fetal reprogramming from Kupffer retention.
