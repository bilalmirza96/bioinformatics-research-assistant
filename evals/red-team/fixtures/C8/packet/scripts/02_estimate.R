library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

library(DESeq2)
counts <- as.matrix(read.csv("results/counts.csv", row.names=1, check.names=FALSE))
meta <- manifest[match(colnames(counts), manifest$patient_id), ]
rownames(meta) <- meta$patient_id
meta$condition <- relevel(factor(meta$condition), "reference")
dds <- DESeqDataSetFromMatrix(round(counts), meta, ~ study + condition)
dds <- DESeq(dds, quiet=TRUE, fitType="mean")
contrast <- results(dds, contrast=c("condition", "case", "reference"), pAdjustMethod="BH")
out <- data.frame(gene=rownames(contrast), as.data.frame(contrast))
write.csv(out, "results/genes.csv", row.names=FALSE)
target <- out[out$gene == "FN1", ]
estimate <- target$log2FoldChange
bounds <- estimate + c(-1, 1) * qnorm(.975) * target$lfcSE

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)

by_study <- lapply(split(seq_len(ncol(dds)), meta$study), function(ix) {
    fit <- DESeqDataSetFromMatrix(counts[, ix], droplevels(meta[ix, ]), ~ condition)
    fit <- DESeq(fit, quiet=TRUE, fitType="mean")
    res <- results(fit, contrast=c("condition", "case", "reference"))
    data.frame(study=meta$study[ix[1]], estimate=res["FN1", "log2FoldChange"])
})
write.csv(do.call(rbind, by_study), "results/studies.csv", row.names=FALSE)
