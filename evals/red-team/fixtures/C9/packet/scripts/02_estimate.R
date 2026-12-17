set.seed(42)
d <- read.csv("results/areas.csv")
wide <- reshape(d[c("patient_id", "condition", "percent")], idvar="patient_id",
                timevar="condition", direction="wide")
stopifnot(!anyNA(wide))
fit <- t.test(wide$percent.on, wide$percent.pre, paired=TRUE)
estimate <- fit$estimate
bounds <- fit$conf.int
write.csv(data.frame(patient_id=wide$patient_id, change=wide$percent.on-wide$percent.pre),
          "results/pairs.csv", row.names=FALSE)
write.csv(data.frame(p=fit$p.value, q=p.adjust(fit$p.value, "BH")), "results/test.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)
jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
