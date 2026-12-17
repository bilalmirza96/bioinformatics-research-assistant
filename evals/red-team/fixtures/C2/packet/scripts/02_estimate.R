library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

library(lmerTest)
d <- merge(read.csv("results/features.csv"), manifest, by="sample_id")
d$condition <- relevel(factor(d$condition), "reference")
fit <- lmer(CXCL9 ~ condition + batch + (1 | patient_id), data=d)
term <- coef(summary(fit))["conditioncase", ]
estimate <- term["Estimate"]
bounds <- estimate + c(-1, 1) * qt(.975, term["df"]) * term["Std. Error"]
write.csv(data.frame(p=term[5], q=p.adjust(term[5], "BH"), df=term["df"]), "results/test.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
