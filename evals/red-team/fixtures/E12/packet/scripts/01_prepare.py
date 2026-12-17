import json
import pandas as pd
from pathlib import Path

samples = pd.DataFrame(json.loads(Path("bra/intake.json").read_text())["samples"])

counts = pd.read_csv("data/raw/sections.csv")
sections = samples[["sample_id", "patient_id"]].merge(counts, validate="one_to_one")
sections.to_csv("results/sections.csv", index=False)

controls = pd.read_csv("data/raw/slides.csv")
controls["positive_percent"] = 100 * controls["positive"] / controls["assessed"]
controls.to_csv("results/controls.csv", index=False)
