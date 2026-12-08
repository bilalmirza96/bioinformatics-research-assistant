# BRA module (own; code from https://github.com/wheaton5/souporcell)
#
# souporcell: assign cells of a pooled capture to donors by genotype, without reference genotypes, and call
# cross-donor doublets. Vireo is the second tool of this module (commands at the end).
#
# Source URL:       https://github.com/wheaton5/souporcell  (README.md, "Easy Installation" and the typical
#                   command; description of clusters.tsv)
#                   Vireo: https://github.com/single-cell-genetics/vireo  (doc/manual.rst, "Demultiplexing for
#                   donors"; rendered at https://vireoSNP.readthedocs.io/en/latest/manual.html)
# Retrieved:        2026-12-02
# Upstream licence: souporcell: MIT (LICENSE file; copyright Haynes Heaton 2019).
#                   Vireo: Apache License 2.0 (LICENSE file).
# Paper DOI:        10.1038/s41592-020-0820-1 (souporcell; Heaton et al., Nature Methods 2020)
#                   10.1186/s13059-019-1865-2 (Vireo; Huang et al., Genome Biology 2019)
#
# Only calls to the published tools; no new algorithm. One pooled capture per run.
# Adapted from the source: the README's singularity command is called through subprocess with the same
# arguments; file names and the number of donors are placeholders; the result table is read with pandas.
# Seed: the souporcell options printed in the README have no seed argument (it uses --restarts); Vireo has
# --randSeed, set to 42 below.
# Resources (README): up to about 24 GB of RAM for human, about twice the BAM size in disk space, several
# hours on 8 threads.
#
# Install (README): singularity pull --arch amd64 library://wheaton5/souporcell/souporcell:release

import subprocess

import pandas as pd

n_donors = 4          # number of donors pooled in this capture (-k)
threads = 8

# ---- souporcell: all six steps (remap, call variants, count alleles, cluster, call doublets, genotypes) ------
# Inputs sit in the current working folder, which is bound to /data: the Cell Ranger BAM, the barcodes.tsv
# of the called cells (gunzip it first) and the reference FASTA.
subprocess.run(
    ["singularity", "exec", "--bind", "./:/data", "souporcell_latest.sif", "souporcell_pipeline.py",
     "-i", "/data/possorted_genome_bam.bam",
     "-b", "/data/barcodes.tsv",
     "-f", "/data/reference.fasta",
     "-t", str(threads),
     "-o", "/data/souporcell_out",
     "-k", str(n_donors)],
    check=True)
# More than 16 donors (README): add  -s True -m khm  (souporcell3 with k-harmonic means).
# With a common-variant VCF the README offers --common_variants, with or without --skip_remap.

# clusters.tsv: barcode, status (singlet/doublet/...), assignment (cluster), log losses (README)
clusters = pd.read_csv("souporcell_out/clusters.tsv", sep="\t")
print(clusters["status"].value_counts())
print(clusters.loc[clusters["status"] == "singlet", "assignment"].value_counts())
# ambient_rna.txt holds the ambient RNA percentage that souporcell estimated; cluster_genotypes.vcf holds the
# genotype of each cluster. Clusters are anonymous: matching a cluster to a named donor needs known genotypes.

# ---- Vireo (second tool; commands from its manual) ------------------------------------------------------------
# Vireo needs variant-by-cell allele counts first (its manual recommends cellsnp-lite; see doc/genotype.rst).
# Install: pip install -U vireoSNP
#   without any genotype:           vireo -c $CELL_DATA -N $n_donor -o $OUT_DIR --randSeed 42
#   with genotypes for all donors:  vireo -c $CELL_DATA -d $DONOR_GT_FILE -o $OUT_DIR
