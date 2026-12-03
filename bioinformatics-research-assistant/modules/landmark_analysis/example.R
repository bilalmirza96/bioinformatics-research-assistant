# BRA module (own; code from https://cran.r-project.org/package=dynpred)
#
# Landmark data set: restart the clock at a fixed landmark time for a feature measured after the time origin.
#
# Source URL:       https://cran.r-project.org/package=dynpred  (reference manual, Examples of the help page
#                   "cutLM"; source file man/cutLM.Rd in https://github.com/cran/dynpred). No vignette.
# Retrieved:        2026-12-02
# Upstream licence: GPL (>= 2) (dynpred DESCRIPTION, version 0.1.2). Short documented usage only; no dynpred
#                   code is copied.
# Paper DOI:        none (software_only). dynpred is the companion package to van Houwelingen & Putter,
#                   "Dynamic Prediction in Clinical Survival Analysis" (Chapman & Hall, 2012).
#
# BRA rules (survival stage, gates Q5 and F5): when the specimen was taken after the time origin, the feature
# was not known when the clock started. Fix one landmark time (for example the date of resection) before
# reading outcomes, keep only patients still at risk then, and state the claim for those patients only.
#
# Only calls to the published package; no new algorithm. The toy data frames are those of the help page.
# Adapted from the help page: set.seed(42) added (BRA rule; nothing here is random); the long-format variants
# with right=FALSE and test2 are left out.

set.seed(42)
library(dynpred)

# A feature that changes value during follow-up, in long format: bp is measured at times bptime.
test0 <- data.frame(id=c(1,1,1,2,2,2),survyrs=c(2.3,2.3,2.3,2.7,2.7,2.7),
  survstat=c(1,1,1,0,0,0),age=c(76,76,76,68,68,68),gender=c(1,1,1,2,2,2),
  bp=c(80,84,88,92,90,89),bptime=c(1,2,2.2,0,1,2))
# Landmark at 1 year, horizon 2.5 years. Patients with the event or censored at or before the landmark are
# removed; administrative censoring is applied at the horizon; the covariate takes its value at the landmark.
cutLM(test0, outcome=list(time="survyrs", status="survstat"),
  LM=1, horizon=2.5, covs=list(fixed=c("age","gender"),varying="bp"),
  format="long", id="id", rtime="bptime")

# An example of a time-varying covariate in wide format; recyrs and recstat
# are time and status of a (cancer) recurrence. Here it is assumed that the
# value of the time-varying covariate is 0 and changes value to 1 at recyrs.
test1 <- data.frame(id=1:4,survyrs=c(7.6,8.4,5.3,2.6),survstat=c(0,1,1,0),
  age=c(48,52,76,18),gender=c(1,2,2,1),recyrs=c(7.6,5.2,0.8,2.6),
  recstat=c(0,1,1,0))
cutLM(test1, outcome=list(time="survyrs", status="survstat"),
  LM=3, horizon=8, covs=list(fixed=c("id","age","gender"),varying="recyrs"))
# The returned landmark data set (column LM holds the landmark time) goes to the model module.
