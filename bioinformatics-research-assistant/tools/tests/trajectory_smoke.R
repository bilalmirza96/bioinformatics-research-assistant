# From plugin root, run Rscript tools/tests/trajectory_smoke.R with both Bioconductor packages installed.
source("modules/slingshot/example.R")
source("modules/tradeseq/example.R")
set.seed(42)
n <- 360
z <- seq(0,1,length.out=n)
x <- cbind(z,rnorm(n,sd=0.05))
rownames(x) <- paste0("cell",seq_len(n))
cluster <- rep(c("early","middle","late"),each=120)
curves <- bra_slingshot(x,cluster,"early")
stopifnot(nrow(curves$pseudotime)==n,cor(z,curves$pseudotime[,1],method="spearman")>.9)
m <- rbind(early=rpois(n,10-8*z),late=rpois(n,1+8*z),flat=rpois(n,3))
colnames(m) <- rownames(x)
models <- bra_tradeseq(m,curves$pseudotime,curves$weights,rep(1000,n))
stopifnot(nrow(models)==3,all(models$converged),any(is.finite(models$q_BH)))
bad <- function(e)inherits(try(force(e),silent=TRUE),"try-error")
stopifnot(bad(bra_slingshot(x,cluster,"absent")),
          bad(bra_tradeseq(m[,n:1],curves$pseudotime,curves$weights,rep(1000,n))),
          bad(bra_tradeseq(m+.2,curves$pseudotime,curves$weights,rep(1000,n))))
cat("PASS: orientation, fitting, convergence, root, alignment and count checks\n")
