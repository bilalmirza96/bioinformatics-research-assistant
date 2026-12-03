# BRA module (own; code from https://github.com/cortes-ciriano-lab/SComatic)
#
# SComatic: somatic single-nucleotide mutations from scRNA-seq (or scATAC-seq) BAM files, without matched DNA.
#
# Source URL:       https://github.com/cortes-ciriano-lab/SComatic
#                   README.md (steps 1 to 4.2 and their parameters) and docs/SComaticExample.md (the example run
#                   on the files in example_data/, which this file follows command by command)
# Retrieved:        2026-12-02
# Upstream licence: no LICENSE file. README, section "License": "SComatic is free for academic use only"; anyone
#                   outside a publicly funded academic, education or research institution needs a commercial
#                   licence from EMBLEM. No SComatic code is copied here; this file only calls its scripts.
# Paper DOI:        10.1038/s41587-023-01863-z (Muyas et al., Nature Biotechnology 2024)
#
# Only calls to the published scripts; no new algorithm. SComatic is a set of command-line Python scripts, so
# this file builds each documented command and runs it.
# Adapted from the source: (1) the shell commands of docs/SComaticExample.md are run through subprocess; (2) the
# bash loop over cell-type BAM files is a Python loop that takes the cell type from the file name the same way
# (the field before ".bam"); (3) paths are variables at the top. Parameter values are those of the example.
#
# Author decision 2026-11-29 (BRA lint S16): doublets are called and removed before this step. The README says
# the same of the annotation file: "do not include doublets in this file".
# Inputs (README): a coordinate-sorted BAM with the cell barcode in the "CB" tag (ideally also "nM" and "NH"),
# and a tab-separated file with the columns Index (cell barcode) and Cell_type. Cell-type names may hold dashes
# and underscores but no spaces or special characters.
# Install first (README): conda create -n SComatic -c bioconda python=3.7 r-base=3.6.1 samtools datamash bedtools;
# pip install -r requirements.txt; Rscript r_requirements_install.R; gunzip the PoN and RNA-editing files.

import random
import subprocess
from pathlib import Path

random.seed(42)  # SComatic has no random step; the seed is set because every BRA script sets it

SCOMATIC = Path("path/to/SComatic")                                   # the cloned repository
sample = "Example"
bam_all = SCOMATIC / "example_data" / "Example.scrnaseq.bam"
meta = SCOMATIC / "example_data" / "Example.cell_barcode_annotations.tsv"
REF = SCOMATIC / "example_data" / "chr10.fa"                          # needs chr10.fa.fai next to it
output_dir = SCOMATIC / "example_data" / "results"
editing = SCOMATIC / "RNAediting" / "AllEditingSites.hg38.txt"        # human hg38
PON = SCOMATIC / "PoNs" / "PoN.scRNAseq.hg38.tsv"                     # human hg38, scRNA-seq
high_quality_bed = SCOMATIC / "bed_files_of_interest" / "UCSC.k100_umap.without.repeatmasker.bed"


def run(cmd):
    """Run one documented command and stop on the first error."""
    cmd = [str(c) for c in cmd]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


# ---- Prepare: unpack and index the reference if that has not been done ----------------------------------------
if not REF.exists():
    run(["gunzip", f"{REF}.gz"])
if not Path(f"{REF}.fai").exists():
    run(["samtools", "faidx", REF])

# ---- Step 1: split the BAM into one BAM per cell type ---------------------------------------------------------
output_dir1 = output_dir / "Step1_BamCellTypes"
output_dir1.mkdir(parents=True, exist_ok=True)
run(["python", SCOMATIC / "scripts/SplitBam/SplitBamCellTypes.py",
     "--bam", bam_all,
     "--meta", meta,
     "--id", sample,
     "--n_trim", 5,
     "--max_nM", 5,
     "--max_NH", 1,
     "--outdir", output_dir1])

# ---- Step 2: collect base counts per cell type ----------------------------------------------------------------
output_dir2 = output_dir / "Step2_BaseCellCounts"
output_dir2.mkdir(parents=True, exist_ok=True)
for bam in sorted(output_dir1.glob("*bam")):
    cell_type = bam.name.split(".")[-2]
    temp = output_dir2 / f"temp_{cell_type}"
    temp.mkdir(parents=True, exist_ok=True)
    run(["python", SCOMATIC / "scripts/BaseCellCounter/BaseCellCounter.py",
         "--bam", bam,
         "--ref", REF,
         "--chrom", "all",
         "--out_folder", output_dir2,
         "--min_bq", 30,
         "--tmp_dir", temp,
         "--nprocs", 1])
    run(["rm", "-rf", temp])

# ---- Step 3: merge the base count matrices --------------------------------------------------------------------
output_dir3 = output_dir / "Step3_BaseCellCountsMerged"
output_dir3.mkdir(parents=True, exist_ok=True)
merged = output_dir3 / f"{sample}.BaseCellCounts.AllCellTypes.tsv"
run(["python", SCOMATIC / "scripts/MergeCounts/MergeBaseCellCounts.py",
     "--tsv_folder", output_dir2,
     "--outfile", merged])

# ---- Step 4.1: first call (beta-binomial tests; defaults need coverage in 2 cell types, variant in 1) ---------
output_dir4 = output_dir / "Step4_VariantCalling"
output_dir4.mkdir(parents=True, exist_ok=True)
run(["python", SCOMATIC / "scripts/BaseCellCalling/BaseCellCalling.step1.py",
     "--infile", merged,
     "--outfile", output_dir4 / sample,
     "--ref", REF])

# ---- Step 4.2: RNA-editing and panel-of-normals filters; clustered mutations are flagged ----------------------
run(["python", SCOMATIC / "scripts/BaseCellCalling/BaseCellCalling.step2.py",
     "--infile", output_dir4 / f"{sample}.calling.step1.tsv",
     "--outfile", output_dir4 / sample,
     "--editing", editing,
     "--pon", PON])

# ---- Keep PASS calls inside the high-quality regions of the genome (suggested in docs/SComaticExample.md) -----
step2 = output_dir4 / f"{sample}.calling.step2.tsv"
passed = output_dir4 / f"{sample}.calling.step2.pass.tsv"
run(["bash", "-c",
     f"bedtools intersect -header -a {step2} -b {high_quality_bed} "
     "| awk '$1 ~ /^#/ || $6 == \"PASS\"' "
     f"> {passed}"])

print(f"PASS somatic calls: {passed}")
# Further documented steps (docs/OtherFunctionalities.md): callable sites per cell type and per cell, the
# genotype of each cell at the variant sites (scripts/SingleCellGenotype/SingleCellGenotype.py) and the
# trinucleotide background. When the RNA-editing file is used the README asks to cite Tan 2017, Kiran 2012
# and Picardi 2017.
