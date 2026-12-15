# BRA module (own; code from https://bioconductor.org/packages/3.23/bioc/vignettes/tradeSeq/inst/doc/fitGAM.html)
# Van den Berge et al. 2020. DOI 10.1038/s41467-020-14766-3. MIT. Accessed 2026-12-15.
bra_tradeseq <- function(counts, pseudotime, weights, library_size, nknots=6L, U=NULL) {
  stopifnot(is.matrix(counts), all(is.finite(counts)), all(counts>=0), all(counts==round(counts)),
            !is.null(colnames(counts)), !anyDuplicated(colnames(counts)), !anyDuplicated(rownames(counts)),
            identical(colnames(counts),rownames(pseudotime)), identical(dimnames(pseudotime),dimnames(weights)),
            identical(dim(pseudotime),dim(weights)), ncol(counts)==nrow(weights),
            all(is.finite(pseudotime)), all(is.finite(weights)), all(weights>=0), all(rowSums(weights)>0),
            length(library_size)==ncol(counts), all(is.finite(library_size)), all(library_size>0),
            all(library_size>=colSums(counts)))
  if (!is.null(names(library_size))) stopifnot(identical(names(library_size),colnames(counts)))
  if (!is.null(U)) stopifnot(identical(rownames(U),colnames(counts)),qr(U)$rank==ncol(U))
  set.seed(42)
  fit <- tradeSeq::fitGAM(counts=counts, pseudotime=pseudotime, cellWeights=weights,
                          offset=log(library_size), U=U, nknots=nknots, verbose=FALSE)
  tab <- as.data.frame(tradeSeq::associationTest(fit))
  tab$converged <- SummarizedExperiment::rowData(fit)$tradeSeq$converged
  tab$pvalue[is.na(tab$converged) | !tab$converged] <- NA_real_
  tab$q_BH <- p.adjust(tab$pvalue, method="BH")
  tab
}
