---
name: project-init
description: Start a BRA omics project - folder, bra/ state files, CLAUDE.md, empty registry.
---

# project-init

1. **Place.** Translational projects live in `Claude_Research/Translational/<Project>/`; other omics work
   under its research track. Never in `/tmp`, `$HOME`, `Datasets/` or a git clone. Large data stays off
   iCloud (`~/Claude/data/<project>/` or the external SSD) and is referenced, with its path, from the
   project `CLAUDE.md`.
2. **Not inside a CRA project.** If an ancestor folder holds `specs/`, `.cra/project.json` or
   `Reports/MASTER_ANALYSIS_REGISTRY*.json`, CRA's clinical guards govern that tree. Make the omics project a
   sibling folder; the clinical project later copies BRA's output table into its own `data/raw/` with a
   manifest.
3. **Scaffold.** `python3 <plugin>/tools/bra_gate.py init --root <project> --name "<Project>" --question "<one sentence>" --modality <scrna|bulk-rna|spatial|atac|chip|methylation|variants|proteomics|multi-omics>`
   This writes `bra/project.json`, templates for `bra/intake.json`, `bra/question.json` and `bra/design.json`, and the folders
   `data/raw`, `data/processed`, `scripts`, `Reports`, `figures`.
4. **Registry.** `python3 <plugin>/tools/bra_registry.py --root <project> init`
5. **CLAUDE.md** with the five workspace sections (Overview, Status, Key paths, Conventions, Open questions).
   Conventions always include: scripts are `scripts/NN_<step>.py` (or `.R`), run in order; outputs go to
   `Reports/` and `figures/`; seed 42.
6. Next stage: intake.
