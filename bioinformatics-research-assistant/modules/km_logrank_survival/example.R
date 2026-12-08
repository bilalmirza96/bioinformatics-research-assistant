# BRA module (own; code from https://github.com/therneau/survival)
#
# Kaplan-Meier curves and the log-rank test for prespecified groups of a frozen patient-level feature.
#
# Source URL:       https://github.com/therneau/survival  (vignettes/survival.Rnw, chunks "survfit1" and
#                   "survdiff"); the same vignette on CRAN:
#                   https://cran.r-project.org/web/packages/survival/vignettes/survival.pdf
#                   Plot: https://github.com/kassambara/survminer  (README.md, "ggsurvplot: Drawing survival
#                   curves", "Fitting survival curves", "Basic plots" and "Customized survival curves")
# Retrieved:        2026-12-02
# Upstream licence: survival LGPL (>= 2) (DESCRIPTION, version 3.8-13); survminer GPL-2 (DESCRIPTION, version
#                   0.5.2). Short documented usage only; no package code is copied.
# Paper DOI:        none (software_only). The survival package asks users to cite its manual (Therneau,
#                   "A Package for Survival Analysis in R") and Therneau & Grambsch 2000 (Springer).
#
# BRA rules (survival stage): the grouping variable is the frozen feature of bra/feature_freeze.json, in groups
# fixed before any outcome column is read. No cutoff is searched here (lint S17). Report events per group.
#
# Only calls to the published packages; no new algorithm. The data sets (ovarian, aml, lung) ship with survival.
# Adapted from the sources: set.seed(42) added (BRA rule; nothing here is random); the survminer README's
# cosmetic arguments (palette, line size, legend labels, theme) are left out of the customized plot.

set.seed(42)
library(survival)

# ---- Kaplan-Meier curves by group (survival vignette, chunk "survfit1") ---------------------------------------
fit1 <- survfit(Surv(futime, fustat) ~ resid.ds, data=ovarian)
print(fit1, rmean= 730)                       # n, events, median and restricted mean per group
summary(fit1, times= (0:4)*182.5, scale=365)  # survival and number at risk at fixed times

# ---- Log-rank test (survival vignette, chunk "survdiff") ------------------------------------------------------
survdiff(Surv(time, status) ~ x, aml)

# ---- Curves with the number at risk (survminer README) -------------------------------------------------------
library("survminer")
fit <- survfit(Surv(time, status) ~ sex, data = lung)
ggsurvplot(fit, data = lung)
ggsurvplot(
  fit,
  data = lung,
  conf.int = TRUE,          # Add confidence interval
  pval = TRUE,              # Add p-value
  risk.table = TRUE         # Add risk table
)
# Exploratory plot only. Publication figures are drawn by CRA visualize from the registered values.
