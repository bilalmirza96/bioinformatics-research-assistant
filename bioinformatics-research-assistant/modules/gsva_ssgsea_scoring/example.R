# BRA module (own; code from https://bioconductor.org/packages/release/bioc/vignettes/GSVA/inst/doc/GSVA.html)
#
# GSVA and ssGSEA: one score per gene set and sample, from a bulk (or pseudobulk) expression matrix.
#
# Source URL:       https://bioconductor.org/packages/release/bioc/vignettes/GSVA/inst/doc/GSVA.html  (vignette
#                   "GSVA: gene set variation analysis", section "Quick start"; source file vignettes/GSVA.Rmd
#                   in https://github.com/rcastelo/GSVA) and the help page "ssgseaParam" (man/ssgseaParam-class.Rd)
# Retrieved:        2026-12-02
# Upstream licence: Artistic-2.0 (GSVA DESCRIPTION, version 3.1.4). Short documented usage only; no GSVA code is
#                   copied.
# Paper DOI:        10.1186/1471-2105-14-7 (Hanzelmann, Castelo, Guinney, BMC Bioinformatics 2013)
#
# BRA rules (survival stage): the gene sets are fixed before scoring. The matrix of scores (signatures x
# samples) becomes the patient-level feature table that is frozen in bra/feature_freeze.json before any
# outcome column is read. GSVA scores depend on the other samples in the matrix, so a discovery cohort and a
# validation cohort are scored apart.
#
# Only calls to the published package; no new algorithm. The data are simulated as in the vignette.
# Adapted from the vignette: set.seed(42) added before the simulation; the ssGSEA call is added from the
# ssgseaParam help page (same arguments: expression data, gene sets).

set.seed(42)
library(GSVA)

p <- 10000 ## number of genes
n <- 30    ## number of samples
## simulate expression values from a standard Gaussian distribution
X <- matrix(rnorm(p*n), nrow=p,
            dimnames=list(paste0("g", 1:p), paste0("s", 1:n)))
X[1:5, 1:5]

## sample gene set sizes
gs <- as.list(sample(10:100, size=100, replace=TRUE))
## sample gene sets
gs <- lapply(gs, function(n, p)
                   paste0("g", sample(1:p, size=n, replace=FALSE)), p)
names(gs) <- paste0("gs", 1:length(gs))

# ---- GSVA: build the parameter object, then call gsva() ------------------------------------------------------
gsvaPar <- gsvaParam(X, gs)
gsvaPar
gsva.es <- gsva(gsvaPar, verbose=FALSE)
dim(gsva.es)
gsva.es[1:5, 1:5]
# For integer RNA-seq counts the vignette sets kcdf="Poisson" in gsvaParam(); log-scale values keep the default.

# ---- ssGSEA: the same call with the ssgseaParam() constructor -------------------------------------------------
ssgseaPar <- ssgseaParam(X, gs)
ssgsea.es <- gsva(ssgseaPar, verbose=FALSE)
dim(ssgsea.es)
