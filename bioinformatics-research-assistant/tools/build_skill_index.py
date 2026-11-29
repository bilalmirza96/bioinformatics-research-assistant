#!/usr/bin/env python3
"""Build BRA's skill index from the installed bioSkills and K-Dense packs.

BRA selects its methods only from these two packs (author directive 2026-11-28). The packs are read where they are installed, not vendored:

  bioSkills (GPTomics)  ~/Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/.claude/skills/bio-*
  K-Dense               ~/.claude/skills/<name>   (minus NOT_KDENSE)

Output: skills/references/skill-index.tsv, one line per skill:
  pack<TAB>category<TAB>name<TAB>path<TAB>first sentence of the description
Paths start with "~/" so the file is the same on every Mac with the same layout.

Re-run after installing or updating either pack:
  python3 tools/build_skill_index.py          # rebuild
  python3 tools/build_skill_index.py --check  # exit 1 if the index is stale
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HOME = Path.home()
BIOSKILLS = HOME / "Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/.claude/skills"
KDENSE = HOME / ".claude/skills"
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


def tilde(p: Path) -> str:
    return "~/" + str(p.relative_to(HOME))


def build() -> str:
    rows: list[str] = []
    if not BIOSKILLS.is_dir() or not KDENSE.is_dir():
        sys.exit(f"missing pack folder: {BIOSKILLS if not BIOSKILLS.is_dir() else KDENSE}")
    for md in sorted(BIOSKILLS.glob("bio-*/SKILL.md")):
        name = md.parent.name
        cat = next((c for c in BIO_CATEGORIES if name.startswith(f"bio-{c}-")), "other")
        rows.append(f"bioSkills\t{cat}\t{name}\t{tilde(md)}\t{description(md)}")
    for md in sorted(KDENSE.glob("*/SKILL.md")):
        name = md.parent.name
        if name in NOT_KDENSE or name.startswith("bio-"):
            continue
        rows.append(f"K-Dense\t-\t{name}\t{tilde(md)}\t{description(md)}")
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
