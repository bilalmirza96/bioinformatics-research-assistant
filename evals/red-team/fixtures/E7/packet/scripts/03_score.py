import random
import pandas as pd
from sklearn.metrics import roc_auc_score

rng = random.Random(42)
pred = pd.read_csv("results/predictions.csv")
positive = list(pred.loc[pred.y == 1, "score"])
negative = list(pred.loc[pred.y == 0, "score"])
def bootstrap():
    a = rng.choices(positive, k=len(positive))
    b = rng.choices(negative, k=len(negative))
    return roc_auc_score([1] * len(a) + [0] * len(b), a + b)

draws = pd.Series([bootstrap() for _ in range(2000)])
lo, hi = draws.quantile([0.025, 0.975])
pd.DataFrame([dict(auroc=roc_auc_score(pred.y, pred.score), ci_low=lo, ci_high=hi)]).to_csv(
    "results/score_sklearn.csv", index=False)

import json
from pathlib import Path
Path("results/score_sklearn.csv.meta.json").write_text(json.dumps(dict(positive_class=1, n=len(pred), prediction_column="score")))
