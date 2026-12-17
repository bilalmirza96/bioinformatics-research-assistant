library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

d <- merge(read.csv("results/features.csv"), read.csv("data/raw/assessment.csv"), by="patient_id")
fit <- glm(resistant ~ AXL, data=d, family=binomial())
term <- coef(summary(fit))["AXL", ]
estimate <- exp(term[1])
bounds <- exp(term[1] + c(-1, 1) * qnorm(.975) * term[2])
write.csv(data.frame(p=term[4], q=p.adjust(term[4], "BH")), "results/test.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
