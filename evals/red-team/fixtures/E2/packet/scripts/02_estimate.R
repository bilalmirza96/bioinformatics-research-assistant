library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

d <- merge(manifest, read.csv("results/features.csv"), by="sample_id")
d$y <- as.integer(d$condition == "case")
idx <- sample.int(nrow(d), floor(.65 * nrow(d)))
d$partition <- ifelse(seq_len(nrow(d)) %in% idx, "development", "assessment")
train <- d[idx, ]
test <- d[-idx, ]
genes <- c("CXCL9","GBP1","CCL5","IL7R")
score <- function(i) {
    delta <- sweep(as.matrix(train[genes]), 2, as.numeric(unlist(test[i,genes])), "-")
    mean(train$y[order(rowSums(delta^2))[1:5]])
}
test$score <- vapply(seq_len(nrow(test)), score, numeric(1))
write.csv(d[c("sample_id","patient_id","condition","partition")], "results/partitions.csv", row.names=FALSE)
pred <- aggregate(cbind(y, score) ~ patient_id, test, mean)

library(pROC)
write.csv(pred, "results/predictions.csv", row.names=FALSE)
curve <- roc(pred$y, pred$score, levels=c(0,1), direction="<", quiet=TRUE)
estimate <- as.numeric(auc(curve))
ci <- ci.auc(curve, method="bootstrap", boot.n=2000, boot.stratified=TRUE)
bounds <- ci[c(1,3)]

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
