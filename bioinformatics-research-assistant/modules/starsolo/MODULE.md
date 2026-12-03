# STARsolo

BRA pointer module (code in pack skill bio-read-alignment-star-alignment)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: unverified.

## What it answers

Gold-standard open-source drop-in replacement for Cell Ranger; produces BAMs + spliced/unspliced counts for RNA velocity.

Question types: any (supporting step).

## Input contract

- raw_fastq
- reference_genome

## Output contract

- unfiltered_droplets
- spliced_unspliced_counts
- aligned_bam

## When not to use

- Starting from pre-computed count matrices/.h5ad; low-RAM machines (<32 GB).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023.

## How to run

The code lives in the pack skill `bio-read-alignment-star-alignment`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
