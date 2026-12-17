import json
import pandas as pd
from pathlib import Path

samples = pd.DataFrame(json.loads(Path("bra/intake.json").read_text())["samples"])

counts = pd.read_csv("data/raw/libraries.csv", index_col="gene")
counts = counts.loc[:, samples["sample_id"]]
counts.columns = samples["patient_id"]
counts.loc[counts.sum(axis=1) >= 20].to_csv("results/counts.csv")
