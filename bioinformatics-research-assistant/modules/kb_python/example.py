# BRA module (own; code from https://github.com/pachterlab/kb_python)
#
# kb-python (kallisto | bustools): FASTQ files of one sample to an unfiltered count matrix.
#
# Source URL:       https://github.com/pachterlab/kb_python  (README.md, sections "kb ref", "kb count" and
#                   "kb sweep"); further tutorials at https://kallisto.readthedocs.io (not opened)
# Retrieved:        2026-12-02
# Upstream licence: BSD 2-Clause (kb_python LICENSE file; copyright Pachter Lab 2019)
# Paper DOI:        10.1038/s41587-021-00870-2 (Melsted, Booeshaghi et al., Nature Biotechnology 2021)
#
# Only calls to the published command-line tool; no new algorithm. One sample per run.
# Adapted from the source: the README's shell commands are called through subprocess with the same arguments;
# file names are placeholders; --h5ad (shown in the README's use cases and "kb sweep" section) is added so
# the unfiltered matrix is written as counts_unfiltered/adata.h5ad.
# No seed applies: pseudoalignment and counting are deterministic for fixed inputs and versions.
# The nascent/mature (spliced and unspliced) workflow is documented in the kallisto tutorials, which were not
# opened for this module; it is not shown here.
#
# Install (README): pip install kb-python   (kallisto and bustools binaries are included)

import subprocess

import anndata as ad

genome_fasta = "path/to/genome.fa.gz"
genome_gtf = "path/to/annotation.gtf.gz"
read1 = "path/to/sample_R1.fastq.gz"    # 10x v3: 16 bp cell barcode + 12 bp UMI
read2 = "path/to/sample_R2.fastq.gz"    # cDNA
out_dir = "kb_out"

# ---- Step 1: build the pseudoalignment index; once per reference (README, "kb ref") --------------------------
subprocess.run(
    ["kb", "ref", "-i", "index.idx", "-g", "t2g.txt", "-f1", "transcriptome.fa", genome_fasta, genome_gtf],
    check=True)
# A prebuilt reference can be downloaded instead (README): kb ref -d mouse -i index.idx -g t2g.txt

# ---- Step 2: pseudoalign and count (README, "kb count") ------------------------------------------------------
# -x names the assay; `kb --list` prints the supported assays.
subprocess.run(
    ["kb", "count", "-i", "index.idx", "-g", "t2g.txt", "-o", out_dir, "-x", "10xv3", "--h5ad", read1, read2],
    check=True)

# ---- Step 3: load the unfiltered matrix ----------------------------------------------------------------------
adata = ad.read_h5ad(f"{out_dir}/counts_unfiltered/adata.h5ad")
print(adata)
# This is an unfiltered droplet matrix. Cell calling, QC and doublet detection come next (stage S02), before
# any normalization. The README's `kb sweep` (cellsweep) is an ambient-removal step: in BRA an ambient step
# of that kind runs only after doublet detection (author decision 2026-11-29), so it is not called here.
