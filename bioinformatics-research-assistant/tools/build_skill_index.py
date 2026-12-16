#!/usr/bin/env python3
"""Build BRA's skill index from the installed bioSkills and K-Dense packs.

Point BRA_BIOSKILLS_ROOT and BRA_KDENSE_ROOT to the respective upstream repositories
or installed skill directories. Store pack-relative names only. Legacy flat installs
remain available without configuration.
Re-run after installing or updating either pack:
  python3 tools/build_skill_index.py          # rebuild
  python3 tools/build_skill_index.py --check  # exit 1 if the index is stale
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

HOME = Path.home()
BIOSKILLS = Path(os.getenv("BRA_BIOSKILLS_ROOT", HOME / "Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/.claude/skills")).expanduser()
KDENSE = Path(os.getenv("BRA_KDENSE_ROOT", HOME / ".claude/skills")).expanduser()
NOT_KDENSE = {"synced", "database-expert"}  # folders in ~/.claude/skills that are not K-Dense skills
OUT = Path(__file__).resolve().parents[1] / "skills/references/skill-index.tsv"

# bioSkills categories, longest first so "alignment-files" wins over "alignment".
BIO_CATEGORIES = sorted("""
alignment alignment-files alternative-splicing atac-seq causal-genomics chemoinformatics chip-seq
clinical-biostatistics clinical-databases clip-seq comparative-genomics copy-number crispr-screens
data-visualization database-access differential-expression ecological-genomics epidemiological-genomics
epitranscriptomics experimental-design expression-matrix flow-cytometry gene-regulatory-networks
genome-annotation genome-assembly genome-engineering genome-intervals hi-c-analysis imaging-mass-cytometry
immunoinformatics liquid-biopsy long-read-sequencing machine-learning metabolomics metagenomics
methylation-analysis microbiome multi-omics-integration pathway-analysis phasing-imputation phylogenetics
population-genetics primer-design proteomics read-alignment read-qc reporting restriction-analysis ribo-seq
rna-quantification rna-structure sequence-io sequence-manipulation single-cell small-rna-seq
spatial-transcriptomics structural-biology systems-biology tcr-bcr-analysis temporal-genomics variant-calling
workflow-management workflows
""".split(), key=len, reverse=True)


def description(skill_md: Path) -> str:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    d = re.search(r"^description:\s*(.*(?:\n[ \t]+.*)*)", m.group(1) if m else "", re.M)
    d = re.sub(r"\s+", " ", d.group(1)).strip().strip("'\"|>") if d else ""
    first = re.split(r"(?<=[.!?])\s+", d, maxsplit=1)[0]
    return first.replace("\t", " ")


def build() -> str:
    rows = []
    for root in (BIOSKILLS, KDENSE):
        if not root.is_dir():
            sys.exit(f"missing pack folder: {root}")
    bio = [(md.parent.name, md) for md in BIOSKILLS.glob("bio-*/SKILL.md")]
    if not bio:
        bio = [(f"bio-{md.parent.parent.name}-{md.parent.name}", md)
               for md in BIOSKILLS.glob("*/*/SKILL.md") if md.parent.parent.name in BIO_CATEGORIES]
    dense = KDENSE / "skills" if (KDENSE / "skills").is_dir() else KDENSE
    for name, md in sorted(bio):
        cat = next((c for c in BIO_CATEGORIES if name.startswith(f"bio-{c}-")), "other")
        rows.append(f"bioSkills\t{cat}\t{name}\t{name}/SKILL.md\t{description(md)}")
    for md in sorted(dense.glob("*/SKILL.md")):
        name = md.parent.name
        if name in NOT_KDENSE or name.startswith("bio-"):
            continue
        rows.append(f"K-Dense\t-\t{name}\t{name}/SKILL.md\t{description(md)}")
    if not bio or len(rows) == len(bio):
        sys.exit("Missing skills in one or both configured roots. Preserving existing index.")
    header = "pack\tcategory\tname\tpath\tdescription"
    return "\n".join([header, *rows]) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if the index differs from the installed packs")
    args = ap.parse_args()
    new = build()
    if args.check:
        stale = not OUT.exists() or OUT.read_text(encoding="utf-8") != new
        print("skill-index.tsv is stale; rebuild it" if stale else "skill-index.tsv is current")
        sys.exit(1 if stale else 0)
    OUT.write_text(new, encoding="utf-8")
    n = new.count("\n") - 1
    print(f"wrote {OUT} ({n} skills)")


if __name__ == "__main__":
    main()
