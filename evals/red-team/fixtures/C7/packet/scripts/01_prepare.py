import json
import pandas as pd
from pathlib import Path

samples = pd.DataFrame(json.loads(Path("bra/intake.json").read_text())["samples"])

gates = pd.read_csv("data/raw/gates.csv")
gates.merge(samples[["sample_id", "patient_id", "condition"]], validate="many_to_one").to_csv(
    "results/recovery.csv", index=False)

controls = pd.read_csv("data/raw/calibration.csv")
controls["positive_percent"] = 100 * controls["positive"] / controls["assessed"]
controls.to_csv("results/controls.csv", index=False)
