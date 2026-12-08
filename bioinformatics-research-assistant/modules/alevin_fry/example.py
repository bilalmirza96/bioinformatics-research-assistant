# BRA module (own; code from https://combine-lab.github.io/alevin-fry-tutorials/2023/simpleaf-piscem/)
#
# alevin-fry through simpleaf (piscem mapper): FASTQ files to an unfiltered count matrix with spliced,
# unspliced and ambiguous counts.
#
# Source URL:       https://combine-lab.github.io/alevin-fry-tutorials/2023/simpleaf-piscem/
#                   ("A Quick Simpleaf Run Through Example", steps 0 to 3), linked from the alevin-fry README
#                   (https://github.com/COMBINE-lab/alevin-fry) as the quickstart guide.
# Retrieved:        2026-12-02
# Upstream licence: BSD 3-Clause (LICENSE files of COMBINE-lab/simpleaf and COMBINE-lab/alevin-fry)
# Paper DOI:        10.1038/s41592-022-01408-3 (He et al., Nature Methods 2022)
#
# Only calls to the published command-line tools; no new algorithm. One sample per run.
# Adapted from the source: the tutorial's shell commands are called through subprocess with the same
# arguments; the tutorial's wget downloads and its shell `find | sort | paste` listing of FASTQ files are
# replaced by local paths and a sorted glob; `ulimit -n 2048` becomes a resource call.
# No seed applies: mapping and counting are deterministic for fixed inputs and versions.
#
# Install (tutorial): conda create -n af -y -c bioconda -c conda-forge simpleaf

import glob
import os
import resource
import subprocess

import scanpy

work = os.path.abspath("af_workdir")
fastq_dir = "path/to/fastqs"                    # FASTQ files of one sample
ref_dir = "path/to/refdata-gex-GRCh38-2024-A"   # 10x reference: fasta/genome.fa and genes/genes.gtf.gz
idx_dir = os.path.join(work, "human-2024-A_splici")
out_dir = os.path.join(work, "sample_quant")
os.makedirs(work, exist_ok=True)

# ---- Step 0: configuration (tutorial "Step 0") ---------------------------------------------------------------
env = dict(os.environ, ALEVIN_FRY_HOME=os.path.join(work, "af_home"))
subprocess.run(["simpleaf", "set-paths"], check=True, env=env)
# The tutorial raises the open-file limit for piscem's intermediate files (ulimit -n 2048)
soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
resource.setrlimit(resource.RLIMIT_NOFILE, (2048 if hard == resource.RLIM_INFINITY else min(2048, hard), hard))

# ---- Step 1: build the spliced+intronic (splici) piscem index; once per reference (tutorial "Step 1") --------
subprocess.run(
    ["simpleaf", "index",
     "--output", idx_dir,
     "--fasta", os.path.join(ref_dir, "fasta", "genome.fa"),
     "--gtf", os.path.join(ref_dir, "genes", "genes.gtf.gz"),
     "--threads", "8",
     "--work-dir", os.path.join(work, "workdir.noindex")],
    check=True, env=env)

# ---- Step 2: map and quantify one sample (tutorial "Step 2") -------------------------------------------------
# FASTQ file names are comma-separated and in the same order for both reads.
reads1 = ",".join(sorted(glob.glob(os.path.join(fastq_dir, "**", "*_R1_*"), recursive=True)))
reads2 = ",".join(sorted(glob.glob(os.path.join(fastq_dir, "**", "*_R2_*"), recursive=True)))
subprocess.run(
    ["simpleaf", "quant",
     "--reads1", reads1,
     "--reads2", reads2,
     "--threads", "16",
     "--index", os.path.join(idx_dir, "index"),
     "--chemistry", "10xv3", "--resolution", "cr-like",
     "--unfiltered-pl", "--anndata-out",
     "--output", out_dir],
    check=True, env=env)

# ---- Step 3: load the output (tutorial "Step 3", Python) -----------------------------------------------------
# X holds the sum of spliced, unspliced and ambiguous counts; each type is also a separate layer.
adata = scanpy.read_h5ad(os.path.join(out_dir, "af_quant", "quants.h5ad"))
print(adata)
# --unfiltered-pl keeps every barcode on the permit list: this is an unfiltered droplet matrix. Cell calling,
# QC and doublet detection come next (stage S02), before any normalization.
