import json
import pandas as pd
from pathlib import Path

samples = pd.DataFrame(json.loads(Path("bra/intake.json").read_text())["samples"])

areas = pd.read_csv("data/raw/sections.csv")
areas = samples[["patient_id", "sample_id", "condition"]].merge(areas, validate="one_to_one")
areas["percent"] = 100 * areas["collagen_mm2"] / areas["stroma_mm2"]
areas.to_csv("results/areas.csv", index=False)

controls = pd.read_csv("data/raw/slides.csv")
controls["positive_percent"] = 100 * controls["positive"] / controls["assessed"]
controls.to_csv("results/controls.csv", index=False)
