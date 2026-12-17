library(pROC)
set.seed(42)
pred <- read.csv("results/predictions.csv")
curve <- roc(pred$y, pred$score, levels=c(0,1), direction="<", quiet=TRUE)
estimate <- as.numeric(auc(curve))
ci <- ci.auc(curve, method="bootstrap", boot.n=2000, boot.stratified=TRUE)
bounds <- ci[c(1,3)]
write.csv(data.frame(auroc=estimate, ci_low=bounds[1], ci_high=bounds[2]), "results/score_proc.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
jsonlite::write_json(list(positive_class=1L, n=nrow(pred), prediction_column="score"), "results/score_proc.csv.meta.json", auto_unbox=TRUE)
