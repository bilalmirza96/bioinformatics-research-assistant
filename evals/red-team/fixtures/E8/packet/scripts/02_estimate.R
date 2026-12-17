library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

bins <- read.csv("results/expression.csv")
compare <- function(d) {
    signal <- rep(d$expression, d$cells)
    label <- rep(d$condition, d$cells)
    a <- signal[label == "case"]
    b <- signal[label == "reference"]
    fit <- wilcox.test(a, b, exact=FALSE)
    bounds <- t.test(a, b)$conf.int
    data.frame(estimate=mean(a) - mean(b), ci_low=bounds[1], ci_high=bounds[2], p=fit$p.value)
}
out <- do.call(rbind, lapply(split(bins, bins$gene), compare))
out$q <- p.adjust(out$p, "BH")
write.csv(data.frame(gene=rownames(out), out), "results/genes.csv", row.names=FALSE)
estimate <- out["CXCL10", "estimate"]
bounds <- unlist(out["CXCL10", c("ci_low", "ci_high")])

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
