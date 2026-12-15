# BRA module (own; code from https://bioconductor.org/packages/3.23/bioc/vignettes/slingshot/inst/doc/vignette.html)
# Street et al. 2018. DOI 10.1186/s12864-018-4772-0. Artistic-2.0. Accessed 2026-12-15.
bra_slingshot <- function(coords, clusters, start_cluster) {
  stopifnot(is.matrix(coords), all(is.finite(coords)), nrow(coords) == length(clusters),
            !anyNA(clusters), length(unique(clusters)) >= 2L, length(start_cluster) == 1L,
            start_cluster %in% clusters, !anyDuplicated(rownames(coords)))
  if (!is.null(names(clusters))) stopifnot(identical(names(clusters), rownames(coords)))
  set.seed(42)
  fit <- slingshot::slingshot(coords, clusterLabels=as.character(clusters), start.clus=start_cluster)
  list(pseudotime=slingshot::slingPseudotime(fit, na=FALSE),
       weights=slingshot::slingCurveWeights(fit), paths=slingshot::slingLineages(fit))
}
