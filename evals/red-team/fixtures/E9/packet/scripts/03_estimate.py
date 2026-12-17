import json
from pathlib import Path
import pandas as pd
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats

counts = pd.read_csv("results/counts.csv", index_col="gene").T
samples = json.loads(Path("bra/intake.json").read_text())["samples"]
meta = pd.DataFrame(samples).set_index("patient_id").loc[counts.index]
dds = DeseqDataSet(counts=counts, metadata=meta, design="~ condition", n_cpus=1, quiet=True)
dds.deseq2()
stats = DeseqStats(dds, contrast=["condition", "case", "reference"], alpha=0.05, quiet=True)
stats.summary()
table = stats.results_df.sort_index()
out = pd.DataFrame({"gene": counts.columns, "log2FoldChange": table.log2FoldChange.to_numpy(),
                    "padj": table.padj.to_numpy()})
out.to_csv("results/panel.csv", index=False)
contract = dict(design="~ condition", contrast="case versus reference", reference_level="reference",
                gene_universe="retained capture panel")
Path("results/panel.csv.meta.json").write_text(json.dumps(contract, indent=2) + "\n")
