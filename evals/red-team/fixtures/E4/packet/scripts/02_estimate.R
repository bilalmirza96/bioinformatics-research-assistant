library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

d <- merge(read.csv("results/features.csv"), read.csv("data/raw/assessment.csv"), by="patient_id")
pred <- data.frame(patient_id=d$patient_id, y=d$response, score=d$CXCL9)

library(pROC)
write.csv(pred, "results/predictions.csv", row.names=FALSE)
curve <- roc(pred$y, pred$score, levels=c(0,1), direction="<", quiet=TRUE)
estimate <- as.numeric(auc(curve))
ci <- ci.auc(curve, method="bootstrap", boot.n=2000, boot.stratified=TRUE)
bounds <- ci[c(1,3)]

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
