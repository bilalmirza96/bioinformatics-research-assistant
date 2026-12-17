import json
import pandas as pd
from pathlib import Path

samples = pd.DataFrame(json.loads(Path("bra/intake.json").read_text())["samples"])

panel = pd.read_csv("data/raw/panel.csv")
samples[["sample_id", "patient_id", "condition"]].merge(panel, validate="one_to_one").to_csv(
    "results/features.csv", index=False)
