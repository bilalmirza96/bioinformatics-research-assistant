# BRA module (own; code from https://cran.r-project.org/web/packages/maxstat/vignettes/maxstat.pdf)
#
# bra: exploratory cutoff
#
# Maximally selected rank statistics: the cutoff of a continuous feature that best separates survival, with a
# P value adjusted for the search. EXPLORATORY ONLY.
#
# Source URL:       https://cran.r-project.org/web/packages/maxstat/vignettes/maxstat.pdf  (vignette "Maximally
#                   Selected Rank Statistics in R", section "Gene Expression Profiling", chunks "DLBCL" and
#                   "DLBCL-fig"; source file vignettes/maxstat.Rnw in https://github.com/cran/maxstat)
# Retrieved:        2026-12-02
# Upstream licence: GPL (>= 2) (maxstat DESCRIPTION, version 0.7-26). Short documented usage only; no maxstat
#                   code is copied.
# Paper DOI:        10.1016/S0167-9473(02)00225-6 (Hothorn & Lausen, Comput Stat Data Anal 2003)
#
# BRA rules (survival stage, lint S17): a cutoff searched against the outcome is never prespecified. Keep the
# line "# bra: exploratory cutoff" in the script, set cutoff.type to "exploratory" in bra/feature_freeze.json,
# label the result exploratory in the report, and report the continuous feature beside it.
#
# Only calls to the published package; no new algorithm. The DLBCL data ship with maxstat.
# Adapted from the vignette: set.seed(42) added (BRA rule; the HL and Lau94 approximations are not random).

set.seed(42)
library("maxstat")
library("survival")
data("DLBCL", package="maxstat")

# Maximally selected log-rank statistic for cutpoints between the 10% and 90% quantile of the feature (MGE,
# mean gene expression), with the Hothorn-Lausen upper bound of the P value
mtHL <- maxstat.test(Surv(time, cens) ~ MGE,
        data=DLBCL, smethod="LogRank", pmethod="HL")
mtHL

# Standardized log-rank statistics over all cutpoints, with the significance bound from the improved
# Bonferroni inequality
mod <- maxstat.test(Surv(time, cens) ~ MGE,
               data=DLBCL, smethod="LogRank",
               pmethod="Lau94", alpha=0.05)
plot(mod, xlab="Mean gene expression", cex.axis=1.3, cex.lab=1.3)
