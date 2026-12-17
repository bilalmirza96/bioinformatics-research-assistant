library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

library(survival)
d <- merge(read.csv("results/features.csv"), read.csv("data/raw/followup.csv"), by="patient_id")
fit <- coxph(Surv(months, event) ~ CXCL9, data=d, ties="efron")
estimate <- exp(coef(fit))
bounds <- exp(confint(fit))
ph <- cox.zph(fit)
write.csv(data.frame(term=rownames(ph$table), ph$table), "results/ph.csv", row.names=FALSE)
p <- coef(summary(fit))[1,5]
write.csv(data.frame(events=sum(d$event), patients=nrow(d), p=p, q=p.adjust(p,"BH")), "results/test.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
