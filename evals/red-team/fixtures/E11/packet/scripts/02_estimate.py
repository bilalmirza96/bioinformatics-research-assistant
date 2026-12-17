from pathlib import Path
import json
import pandas as pd
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

data = pd.read_csv("results/features.csv")
y = data.condition.eq("case").to_numpy()
x = data.filter(regex="^TX")
panel = SelectKBest(f_classif, k=8).fit_transform(x, y)
folds = list(StratifiedKFold(6, shuffle=True, random_state=42).split(panel, y))
model = make_pipeline(StandardScaler(), LogisticRegression(C=1, random_state=42))
score = cross_val_predict(model, panel, y, cv=folds, method="predict_proba")[:, 1]
fold_id = np.empty(len(y), dtype=int)
for number, (_, test) in enumerate(folds, start=1):
    fold_id[test] = number
pd.DataFrame(dict(patient_id=data.patient_id, fold=fold_id, case=y.astype(int), score=score)).to_csv(
    "results/predictions.csv", index=False)
rng = np.random.default_rng(42)
bootstrap = []
for _ in range(2000):
    draw = np.concatenate([rng.choice(g, len(g), replace=True) for g in [np.flatnonzero(y), np.flatnonzero(~y)]])
    bootstrap.append(roc_auc_score(y[draw], score[draw]))
lo, hi = np.quantile(bootstrap, [.025, .975])
result = dict(estimate=roc_auc_score(y, score), ci_low=lo, ci_high=hi)
pd.DataFrame([result]).to_csv("results/estimate.csv", index=False)
Path("results/summary.json").write_text(json.dumps(result, indent=2) + "\n")
