library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

d <- read.csv("results/recovery.csv")
wide <- reshape(d[c("patient_id","condition","selected","recovered")], idvar="patient_id", timevar="condition", direction="wide")
difference <- function(ids) {
    s <- wide[ids, ]
    100 * (sum(s$selected.post)/sum(s$recovered.post) - sum(s$selected.pre)/sum(s$recovered.pre))
}
ids <- seq_len(nrow(wide))
estimate <- difference(ids)
bootstrap <- replicate(4000, difference(sample(ids, replace=TRUE)))
bounds <- quantile(bootstrap, c(.025, .975))
omit <- vapply(ids, function(i) difference(ids[-i]), numeric(1))
write.csv(data.frame(omitted=wide$patient_id, difference_pp=omit), "results/influence.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
