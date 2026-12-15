# Slingshot (experimental)

BRA module (own; code from https://bioconductor.org/packages/3.23/bioc/vignettes/slingshot/inst/doc/vignette.html)

Fit smooth branching curves to related cell states in a common expression embedding. Confirm continuity before fitting. A fitted tree alone cannot establish lineage or direction.

## Use

Supply cells by continuous expression dimensions, aligned cluster labels and one plausible starting cluster.
Use the same cells for each comparator. Inspect disconnected components before fitting.
The pseudotime matrix includes extrapolations. Interpret each column with its corresponding curve weights.
Keep the smooth paths separate. State the root assumption and try alternative roots.
The existing slingshot_paga pointer remains available for pack guidance.

```r
source("modules/slingshot/example.R")
paths <- bra_slingshot(coords, clusters, start_cluster)
```

## Validation

Compare with DPT and Palantir. Check path topology, state order, possible roots and study replication.
Keep experimental outputs separate from production. Record inputs, seed, package versions and failures.

[Paper](https://doi.org/10.1186/s12864-018-4772-0) | [Vignette](https://bioconductor.org/packages/3.23/bioc/vignettes/slingshot/inst/doc/vignette.html) | Tested with slingshot 2.20.0 under R 4.6.2.
