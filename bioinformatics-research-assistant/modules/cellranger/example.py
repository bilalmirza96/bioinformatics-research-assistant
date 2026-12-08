# BRA module (own; code from https://github.com/10XGenomics/cellranger)
#
# Cell Ranger `count`: 10x Chromium FASTQ files of one sample to BAM, unfiltered and filtered count matrices.
#
# Source URL:       https://github.com/10XGenomics/cellranger  (README.md; command-line definition of
#                   `cellranger count` with its help text in lib/rust/cr_wrap/src/bin/cellranger.rs,
#                   fastqs.rs, create_bam_arg.rs and mrp_args.rs)
#                   The 10x documentation site (https://www.10xgenomics.com/support/software/cell-ranger) refused
#                   automated reading on 2026-12-02, so the tutorial page was NOT opened; read it before a run.
# Retrieved:        2026-12-02
# Upstream licence: 10x Genomics licence in the repository LICENSE file (not open source): internal use only,
#                   in connection with 10x Genomics products or data from them; no redistribution or
#                   sublicensing. Release binaries come from the 10x downloads page under 10x's own terms.
# Paper DOI:        10.1038/ncomms14049 (Zheng et al., Nature Communications 2017)
#
# Only a call to the published pipeline; no new algorithm. One sample per run. No Cell Ranger code is copied.
# Adapted from the source: the arguments below are those the command-line definition marks as required
# (--id, --transcriptome, --fastqs, --create-bam) plus --sample, --localcores and --localmem; values are
# placeholders. Output file names (outs/raw_feature_bc_matrix.h5, outs/filtered_feature_bc_matrix.h5,
# outs/possorted_genome_bam.bam) are taken from the CellBender, souporcell and DropletQC documentation, which
# name these Cell Ranger outputs; confirm them against the 10x documentation for your version.
# No seed applies to this call. Flex (probe-based) samples use `cellranger multi`, not `count` (source text).
#
# Install (README): download the supported release binaries from
#                   https://www.10xgenomics.com/support/software/cell-ranger/downloads

import os
import subprocess

import scanpy as sc

run_id = "sample1"                               # run id and output folder name: letters, digits, _ and -
transcriptome = "path/to/refdata-gex-GRCh38-2024-A"   # 10x-compatible transcriptome reference folder
fastq_dir = "path/to/fastqs"
sample_prefix = "sample1"                        # prefix of the FASTQ file names to select

subprocess.run(
    ["cellranger", "count",
     f"--id={run_id}",
     f"--transcriptome={transcriptome}",
     f"--fastqs={fastq_dir}",
     f"--sample={sample_prefix}",
     "--create-bam=true",        # required argument; the BAM is needed for souporcell, Vireo and DropletQC
     "--localcores=16",          # max cores the pipeline may request (local jobs)
     "--localmem=64"],           # max GB the pipeline may request (local jobs)
    check=True)
# Chemistry is detected automatically (the recommended mode). Intronic reads are counted by default
# (--include-introns defaults to true).

outs = os.path.join(run_id, "outs")
# Unfiltered droplet matrix: the input for CellBender, SoupX background and empty-droplet methods
raw = sc.read_10x_h5(os.path.join(outs, "raw_feature_bc_matrix.h5"))
# Cell Ranger's own cell calls: the input for doublet detection and per-sample QC (stage S02)
adata = sc.read_10x_h5(os.path.join(outs, "filtered_feature_bc_matrix.h5"))
adata.var_names_make_unique()
print(raw.shape, adata.shape)
