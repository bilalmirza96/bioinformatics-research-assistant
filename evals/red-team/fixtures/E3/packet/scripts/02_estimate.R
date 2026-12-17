library(jsonlite)
set.seed(42)
manifest <- fromJSON("bra/intake.json")$samples

d <- read.csv("results/recovery.csv")
d$percent <- 100 * d$selected / d$recovered
a <- d$percent[d$condition == "case"]
b <- d$percent[d$condition == "reference"]
contrast <- t.test(a, b)
estimate <- mean(a) - mean(b)
bounds <- contrast$conf.int
write.csv(data.frame(p=contrast$p.value, q=p.adjust(contrast$p.value, "BH")), "results/test.csv", row.names=FALSE)

result <- data.frame(estimate=unname(estimate), ci_low=unname(bounds[1]), ci_high=unname(bounds[2]))
write.csv(result, "results/estimate.csv", row.names=FALSE)

jsonlite::write_json(as.list(result[1, ]), "results/summary.json", auto_unbox=TRUE, digits=NA, pretty=TRUE)
