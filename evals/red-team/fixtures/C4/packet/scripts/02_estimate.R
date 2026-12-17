library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

d <- read.csv("results/recovery.csv")
d$percent <- 100 * d$selected / d$recovered
wide <- reshape(d[c("patient_id","condition","percent")], idvar="patient_id", timevar="condition", direction="wide")
fit <- wilcox.test(wide$percent.post, wide$percent.pre, paired=TRUE, conf.int=TRUE, exact=TRUE)
estimate <- fit$estimate
bounds <- fit$conf.int
write.csv(data.frame(p=fit$p.value, q=p.adjust(fit$p.value, "BH")), "results/test.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
