# BRA module (own; code from https://cran.r-project.org/package=timeROC)
#
# Time-dependent ROC curve and AUC of a continuous marker under right censoring, with confidence intervals.
#
# Source URL:       https://cran.r-project.org/package=timeROC  (reference manual, Examples of the help pages
#                   "timeROC" and "confint"; source files man/timeROC.Rd and man/confint.Rd in
#                   https://github.com/cran/timeROC). The package has no vignette.
# Retrieved:        2026-12-02
# Upstream licence: GPL (>= 2) (timeROC DESCRIPTION, version 0.4.1). Short documented usage only; no timeROC
#                   code is copied.
# Paper DOI:        10.1002/sim.5958 (Blanche, Dartigues, Jacqmin-Gadda, Stat Med 2013)
#
# BRA rules (survival stage): the marker is the frozen feature of bra/feature_freeze.json. Fix the time points
# before reading outcomes. An AUC from the cohort that built the score is optimistic; report it on held-out or
# independent patients. No cutoff is chosen from the curve.
#
# Only calls to the published package; no new algorithm. The pbc data ship with survival.
# Adapted from the help pages: set.seed(42) added (confint simulates the confidence bands, n.sim=2000);
# head(pbc) is left out.

set.seed(42)
library(timeROC)
library(survival)

##-------------Without competing risks-------------------
data(pbc)
pbc<-pbc[!is.na(pbc$trt),] # select only randomised subjects
pbc$status<-as.numeric(pbc$status==2) # create event indicator: 1 for death, 0 for censored

# we evaluate bilirubin as a prognostic biomarker for death.
# Kaplan-Meier estimator for the censoring weights (default); iid=TRUE keeps what confint needs
ROC.bili<-timeROC(T=pbc$time,
                  delta=pbc$status,marker=pbc$bili,
                  cause=1,weighting="marginal",
                  times=quantile(pbc$time,probs=seq(0.2,0.8,0.1)),
                  iid=TRUE)
ROC.bili
confint(ROC.bili)
