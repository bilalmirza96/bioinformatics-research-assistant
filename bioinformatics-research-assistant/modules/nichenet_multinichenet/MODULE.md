# NicheNet / MultiNicheNet

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Ranks sender ligands by how well their known target genes explain the genes that changed in a receiver cell type
(NicheNet); MultiNicheNet does this across many samples and conditions with donor-level pseudobulk differential
expression.

Question types: cell_communication.

Natural next steps (extensions, not answers): `decoupler`, `commot`, `liana_plus`.

## Tools in this module

- **NicheNet** (primary, peer_reviewed): ranks ligands expressed by sender cells by how well their
  prior-knowledge target genes match a gene set of interest in the receiver. R, GPL-3,
  https://github.com/saeyslab/nichenetr.
- **MultiNicheNet** (preprint): the multi-sample, multi-condition version. It uses pseudobulk differential
  expression per sample and cell type to find ligand-receptor pairs that differ between conditions. R, GPL-3,
  https://github.com/saeyslab/multinichenetr. Paper: Browaeys et al., bioRxiv 2023,
  doi:10.1101/2023.06.13.544751 (Crossref posted-content; no journal version found on Crossref on 2026-12-02).
  Label MultiNicheNet results as from a preprint method.

## Input contract

- normalized_expression
- cell_type_labels
- receiver_gene_set_from_donor_level_de
- sample_and_condition_labels_multinichenet

## Output contract

- prioritized_ligands_and_targets

## When not to use

- Ligand-receptor co-expression motivates an experiment; it does not show signalling.
- Ligand activity is a ranking from a prior-knowledge network; a high rank is a candidate, not a demonstrated
  upstream cause.
- Do not use single-sample NicheNet for a multi-donor comparison unless the receiver gene set comes from
  donor-level differential expression; use MultiNicheNet.
- MultiNicheNet needs replicate samples per condition and enough cells per sample and cell type for pseudobulk.
- MultiNicheNet is preprint-level evidence (bioRxiv 2023); label it so in a report.

## Claim ceiling

Ligand-receptor co-expression motivates an experiment; it does not show signalling. A scored pair means the
ligand transcript is in one cell group and the receptor transcript in another. It says nothing about protein,
secretion, contact, binding or a response in the receiver. Report results as candidate interactions and name the
experiment or the spatial or protein data that would test them.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (NicheNet): Browaeys R, Saelens W, Saeys Y. NicheNet: modeling intercellular communication by
  linking ligands to target genes. Nature Methods 2020. doi:10.1038/s41592-019-0667-5 (PMID 31819264). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Packages: both repository pages returned HTTP 200 on 2026-12-02. Install:
  `devtools::install_github("saeyslab/nichenetr")`, then `devtools::install_github("saeyslab/multinichenetr")`.
- Independent benchmark (NicheNet only): Liu Z, Sun D, Wang C. Genome Biology 2022;23:218.
  doi:10.1186/s13059-022-02783-y. CellChat, CellPhoneDB, NicheNet and ICELLNET did better overall among 16 tools
  scored against spatial distance; the authors advise at least two methods. No independent benchmark of
  MultiNicheNet is recorded.

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication` (NicheNet downstream ligand activity).
Invoke that skill. The pack skill does not name MultiNicheNet; for a multi-donor comparison follow the
multinichenetr vignettes and BRA's donor-level rule above. CPU only.

## How to cite

Browaeys R, Saelens W, Saeys Y. Nature Methods 2020. doi:10.1038/s41592-019-0667-5. For MultiNicheNet: Browaeys
R, et al. bioRxiv 2023. doi:10.1101/2023.06.13.544751 (preprint)
