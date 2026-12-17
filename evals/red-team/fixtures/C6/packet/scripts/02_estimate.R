library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

library(glmnet)
d <- merge(manifest, read.csv("results/features.csv"), by="sample_id")
d$y <- as.integer(d$condition == "case")
train <- d[d$study == "Estuary", ]
test <- d[d$study == "Inlet", ]
donors <- unique(train[c("patient_id","y")])
donors$fold <- ave(seq_len(nrow(donors)), donors$y, FUN=function(idx) sample(rep(1:4, length.out=length(idx))))
train <- merge(train, donors[c("patient_id","fold")], by="patient_id")
genes <- c("CXCL9","GBP1","CCL5","IL7R")
model <- cv.glmnet(as.matrix(train[genes]), train$y, family="binomial", alpha=0,
                   foldid=train$fold, type.measure="deviance")
test$score <- drop(predict(model, as.matrix(test[genes]), s="lambda.min", type="response"))
test$fold <- NA_integer_
partition <- rbind(train[c("patient_id","sample_id","study","fold")], test[c("patient_id","sample_id","study","fold")])
write.csv(partition, "results/partitions.csv", row.names=FALSE)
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
