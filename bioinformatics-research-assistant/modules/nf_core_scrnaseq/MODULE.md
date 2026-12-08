# nf-core/scrnaseq

BRA pointer module (code in pack skill bio-workflow-management-nf-core-pipelines)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: CLI. Evidence level: peer_reviewed.

## What it answers

Runs alignment and counting for many samples as one containerized, version-pinned Nextflow pipeline (simpleaf,
kallisto, STARsolo or Cell Ranger); use for multi-sample or multi-study processing that must be auditable.

nf-core/scrnaseq: Nextflow pipeline for alignment and counting with simpleaf, kallisto, STARsolo or Cell Ranger,
in pinned containers.

Question types: any (supporting step).

Natural next steps (extensions): `cellbender`, `scdblfinder`, `mad_qc`.

## Input contract

- FASTQ files and a samplesheet; genome FASTA and GTF; the chemistry (`--protocol`).

## Output contract

- Count matrices per sample (h5ad and other formats), a MultiQC report, and the pipeline's software versions.

## When not to use

- Overkill for interactive single-cohort exploration; essential for multi-study atlas ingestion.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): downstream of the pipeline, doublet detection runs
  before SoupX or DecontX; CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16.

## Evidence

- Method paper: Ewels PA, et al. The nf-core framework for community-curated bioinformatics pipelines. Nature
  Biotechnology 2020. doi:10.1038/s41587-020-0439-x (PMID 32055031). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://nf-co.re/scrnaseq (HTTP 200 on 2026-12-02). Install: `nextflow run nf-core/scrnaseq -profile
  <docker/singularity/.../institute> --input samplesheet.csv --fasta <genome.fa> --gtf <annotation.gtf>
  --protocol 10XV2 --aligner <simpleaf/kallisto/star/cellranger> --outdir <OUTDIR>`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Open Problems Nat Biotechnol 2025 (uses Nextflow); nf-core.
- Notes: paper is the nf-core framework paper (Ewels et al. 2020). The pipeline itself is cited by its Zenodo
  record, doi:10.5281/zenodo.3568187 (DataCite DOI, resolves HTTP 200; not a Crossref record), as the pipeline
  README asks. Pipeline licence MIT. Run command from the pipeline README. The registry name also listed
  Nextflow DSL2 and Snakemake, which are workflow languages covered by the pack skills
  bio-workflow-management-nextflow-pipelines and bio-workflow-management-snakemake-workflows. The pack skill
  bio-workflow-management-nf-core-pipelines does not name scrnaseq specifically (grep 2026-12-02).

## How to run

The code lives in the pack skill `bio-workflow-management-nf-core-pipelines`. Invoke that skill; this page adds
only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). Needs
Nextflow and Docker, Singularity or conda. Pin the pipeline version with `-r`.

## How to cite

Ewels PA, et al. Nat Biotechnol 2020. doi:10.1038/s41587-020-0439-x (nf-core). Cite the pipeline release by its
Zenodo record, doi:10.5281/zenodo.3568187.
