# tradeSeq (experimental)

BRA module (own; code from https://bioconductor.org/packages/3.23/bioc/vignettes/tradeSeq/inst/doc/fitGAM.html)

Model gene expression across inferred trajectories using negative binomial generalized additive models. Treat cell-level tests as exploratory. Validate trends across patients. Keep failed or nonestimable fits visible.

## Use

Supply a dense genes-by-cells panel of raw counts. Align cell IDs with both Slingshot matrices.
Supply total library sizes from the full matrix. For large panels, split rows into blocks.
The optional design matrix U must have full rank and aligned row names.
The example fits six knots by default. Check knot sensitivity before interpretation.
Use the reported convergence flags and keep missing tests missing. A zero p-value can indicate numerical underflow.
Adjust across the entire prespecified family if combining blocks. Validate associations using independent patients.

```r
source("modules/tradeseq/example.R")
tests <- bra_tradeseq(counts, paths$pseudotime, paths$weights, library_size)
```

## Validation

Compare with Patient-level pseudobulk expression trends. Assess convergence, estimability, donor consistency and sensitivity to lineage weights and knots.
Keep experimental outputs separate from production. Record inputs, seed, package versions and failures.

[Paper](https://doi.org/10.1038/s41467-020-14766-3) | [Vignette](https://bioconductor.org/packages/3.23/bioc/vignettes/tradeSeq/inst/doc/fitGAM.html) | Tested with tradeSeq 1.26.0 under R 4.6.2.
