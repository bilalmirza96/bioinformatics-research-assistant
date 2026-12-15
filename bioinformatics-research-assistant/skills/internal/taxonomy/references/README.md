# BRA cell-state knowledge base

Edition 3 · 15 December 2026 · [BRA scoring dictionary](functional_taxonomy.json) 0.5.4-bra.1

Use the [trust ladder and release notes](scoring.md) for current scoring decisions and the
[original supplement checks](supplements.md) for source rows. Earlier cards describe base 0.5.3.

Start with the [marker and synonym review](review.md) for paper findings, linked marker lists,
countermarker cautions and unresolved genes. It supersedes the original text-locator notes below.

121 non-malignant TME state cards across ten lineages. Start with the closest supported identity.
Each card includes local terminology, functional hypotheses, alternatives, candidate panels, related
labels and a literature trail. The [seven shared programmes](programmes.md) can span several identities.

- [Myeloid](myeloid-states.md) — 22 states
- [Fibroblast](fibroblast-states.md) — 14 states
- [Mural](mural-states.md) — 4 states
- [Endothelial](endothelial-states.md) — 10 states
- [Dendritic](dendritic-states.md) — 8 states
- [Mast](mast-states.md) — 2 states
- [T cell](t_cell-states.md) — 21 states
- [NK cell](nk_cell-states.md) — 4 states
- [B and Plasma](b_and_plasma-states.md) — 8 states
- [Host parenchyma](host_parenchyma-states.md) — 28 states

## What changes in a review

| Input | Tempting shortcut | Recommended interpretation |
|---|---|---|
| FOLR2-positive macrophages in liver | Assign perivascular resident origin | Compare Kupffer and interstitial states. Leave location and origin open. [Worked example](myeloid.md) |
| High SPP1 | Assume hypoxia and angiogenesis | Separate the three features. [Guimarães Fig. 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11228020/) distinguishes hypoxic and angiogenic programmes. |
| CD207-positive DC2 | Rename as Langerhans cells | Preserve the catalog’s “Langerhans-like” qualifier. The [source population](https://pmc.ncbi.nlm.nih.gov/articles/PMC11228020/) is described as distinct in Fig. 2. |
| Heat-shock-rich T cells | Discard as a processing artifact | Keep both biological stress and handling as possibilities. [Chu et al.](https://pubmed.ncbi.nlm.nih.gov/37248301/) describe a tumour stress state. |
| Cycling B cells | Assign a proliferating plasmablast | Compare noncycling features of germinal-centre and secretory cells. Keep cycling as an overlay if unresolved. |

## Why TAM prognosis needs context

[Nalio Ramos et al.](https://pubmed.ncbi.nlm.nih.gov/35325594/) associated higher FOLR2-positive macrophage density
with better survival in breast cancer. [Guimarães et al.](https://pubmed.ncbi.nlm.nih.gov/38972873/) describe adverse
associations in ovarian and triple-negative breast cancers. Definitions, populations and endpoints differ.
Do not transfer a prognostic direction from a marker to a new cohort. [Bill et al.](https://pubmed.ncbi.nlm.nih.gov/37535729/)
describe a relative expression axis. [Murray et al.](https://pubmed.ncbi.nlm.nih.gov/25035950/) discuss activation nomenclature.
Neither establishes the local codes as universal names.

## Review and maintenance

[Source register](sources.md) covers every primary catalog PMID plus three macrophage references.
A locator indicates a case-insensitive text match for a source term or prefix in retrieved PMC text.
Short names can match unrelated passages. Missing matches can reflect partial text or supplementary tables.
Consult the original figure or supplement for consequential distinctions. Alias citations, individual genes,
ontology currency, regulatory activity and independent replication remain incompletely reviewed.

Use `bra.py taxonomy "RTM_Int"` for a read-only lookup. The external catalog supplies matches.
The cards remain readable offline without it. A version mismatch requires reconciliation before automatic reuse.
When a catalog changes, compare IDs, definitions, source labels and panels. Carry forward notes only after
checking affected mappings. Keep paper notes in the register and record corrections separately.

[Proposed mapping reviews](proposed_changes.md) identify specific questions. No catalog changes are applied.
Performance on unseen cells and reviewer agreement remain unmeasured.
