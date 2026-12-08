# BRA module (own; code from https://glmnet.stanford.edu/articles/Coxnet.html)
#
# Elastic-net Cox regression with a cross-validated penalty (glmnet): a multi-feature prognostic signature.
#
# Source URL:       https://glmnet.stanford.edu/articles/Coxnet.html  (vignette "Regularized Cox Regression",
#                   sections "Basic usage for right-censored data" and "Cross-validation"; source file
#                   vignettes/Coxnet.Rmd in https://github.com/cran/glmnet)
# Retrieved:        2026-12-02
# Upstream licence: GPL-2 (glmnet DESCRIPTION, version 5.2). Short documented usage only; no glmnet code is copied.
# Paper DOI:        10.18637/jss.v039.i05 (Simon, Friedman, Hastie, Tibshirani, J Stat Softw 2011)
#
# BRA rules (survival stage): fit on the discovery cohort only. Any screening of features belongs inside the
# cross-validation. Freeze the selected features, their coefficients and the preprocessing before a validation
# outcome is read (bra/feature_freeze.json). Report the number of events beside the number of features.
#
# Only calls to the published package; no new algorithm. CoxExample ships with glmnet.
# Adapted from the vignette: set.seed(42) replaces set.seed(1) before cv.glmnet (BRA seed rule).
# glmnet 5.x warns that the default cox.ties changes from "breslow" to "efron" in v5.1; the vignette passes
# cox.ties = "efron" to match survival::coxph. Set it explicitly in project code.

set.seed(42)
library(glmnet)
library(survival)

# ---- Basic usage for right-censored data ---------------------------------------------------------------------
data(CoxExample)
x <- CoxExample$x          # n x p matrix: one row per patient, one column per feature
y <- CoxExample$y          # two columns, "time" and "status"; the vignette recommends a Surv() object
y[1:5, ]

fit <- glmnet(x, y, family = "cox")
plot(fit)
coef(fit, s = 0.05)        # coefficients at one value of lambda

# ---- Cross-validation (Harrell C index; higher is better) ----------------------------------------------------
cvfit <- cv.glmnet(x, y, family = "cox", type.measure = "C")
plot(cvfit)
cvfit$lambda.min
cvfit$lambda.1se
# The signature to freeze is the set of non-zero coefficients at the chosen lambda, read with the documented
# `s` argument of coef().
