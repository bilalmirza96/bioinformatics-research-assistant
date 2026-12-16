# Independent discovery before reference comparison

Phase 10 · implementation pending validation. Use the existing question, design, registered scripts and execution authorization. Never run discovery, scoring or reconciliation in a no-compute session. The assistant binds the stages and records provenance. No separate user form or approval is needed.

## Scope and order

1. For new scRNA-seq fine-state discovery use single_cell_core version 2. Reuse approved QC, doublet handling, broad lineage and sample provenance. Keep transfer-only questions and previously approved workflows in their original scope. Do not relabel a previously reference-guided analysis as blind. When a valid independent discovery already exists, reuse it.
2. Select the relevant published workflows from the established skill packs first. Use bio-single-cell-clustering and scanpy for the discovery stage, bio-single-cell-markers-annotation for marker interpretation and scikit-learn when factor programmes are relevant. Document coverage gaps. Do not select features, resolution, factor count or study subsets to reproduce a literature label or outcome.
3. Discover within the approved cohort. Preserve unlabeled populations even when the reference has fewer states. Keep continuous or overlapping programmes separate from population IDs. Record competing technical explanations, especially donor dominance, tissue mixture, batch, ambient RNA and doublets, only where relevant.
4. Freeze the observations before opening fine-state panels, label transfer results, prior fine labels or project memory that names the expected states. Withhold entire related studies or cohorts for independent assessment when the claim calls for it. A held-out set must also be excluded from fitted preprocessing and parameter selection.
5. Compare in a separate script. Retain local IDs alongside the original deposited names, candidate references, marker disagreements and unknowns. Do not force one-to-one correspondence. Unmatched observations may reflect assay coverage, continuous variation, rare populations or artifacts. Seek additional evidence only if it changes the intended conclusion.

## Agent binding for authorized work

The optional adapter in tools/bra_independent.py uses Scanpy PCA, nearest neighbors and Leiden. It receives a matrix and metadata vectors rather than an annotated object. It builds a fresh representation from nonnegative log-normalized expression with unique gene symbols and no reference labels. Select settings for the approved data and pin dependencies. The adapter is intended for in-memory scRNA-seq. For other modalities, scales or designs, reuse an appropriate established discovery method and pass its neutral findings to bra_discovery.freeze.

Use these calls inside separate registered project scripts with BRA tools on the import path. Bind both scripts, their inputs, outputs, BRA helper files and environment locks in the workflow. Keep the taxonomy JSON out of the discovery node. Make the frozen JSON an input to annotation and the exact catalog a reference dependency of annotation only. Use unique run IDs per change in inputs or settings. Reuse the same ID for unchanged records.

```python
# Discovery script after QC and log normalization
import bra_independent
labels, weights, frozen_sha256 = bra_independent.discover_and_freeze(
    root, run_id, log_expression, gene_symbols, study_ids, donor_ids,
    source_ids=origin_ids, lineage=broad_lineage, tissue=specimen_site,
    blinded=independence_documented, cell_ids=cell_ids, **approved_settings)
```

The settings are n_features, n_pcs, neighbors, resolution, top_genes and optional factors. Use factors only for an approved programme question. NMF weights are continuous and can overlap. F0 is the first weight column. Save labels and weights with the exact ordered cell IDs locally using the normal script output contract. The frozen record retains digests of the row-aligned outputs. Discovery stores no patient identifiers in those arrays of summary statistics. Use opaque study and origin identifiers. Include all study-qualified donor and cohort groups needed to recognize reused cohorts and atlas derivatives.

The adapter's descriptive marker contrast is each donor's mean log expression inside a population minus outside it, within the same study and input scope. Only paired donors contribute. Average donors within study and studies equally. Keep the top positive genes and their per-study contrasts. A missing paired comparison yields an empty panel. No significance test, population prevalence estimate or independently validated marker follows from clustering. Programme loadings have no direction-of-replication call. This contrast and the comparison ordering below are BRA heuristics.

```python
# Later annotation script
import bra_discovery
comparison = bra_discovery.reconcile(
    root, run_id, catalog=pinned_path,
    score_inputs=dict(log_expression=log_expression, genes=gene_symbols,
                      cell_ids=cell_ids, labels=labels, study_ids=study_ids,
                      donor_ids=donor_ids, frozen_sha256=frozen_sha256))
```

Use `brief --blind` before freezing and `brief --full` afterwards. Prior exposure to expected labels still needs disclosure.
The catalog follows lookup pin precedence. Use the exact catalog lineage key or omit lineage to compare all lineages.
Inspect raw names, aliases, withheld evidence and countermarkers. BRA requires three shared genes outside tiers C, D and X
for a descriptive candidate, including a specific gene where the panel defines one. Incompatible sites and broader overlaps
remain context only and cannot by themselves justify an extension. This is a local heuristic. Missing markers are unknown.

### S6 quantitative comparison

For authorized human RNA annotation supply score_inputs automatically from the existing discovery
handoff. Do not ask for a new manifest. Use the same full log-normalized expression matrix, dtype,
unique symbols, ordered cell IDs, study-qualified donors and local IDs. Reuse the frozen digest.
Discovery binds those inputs without loading any reference. An inconsistent binding stops scoring.
A legacy freeze without that binding or missing Scanpy yields a recorded gap and descriptive review.
Omit score_inputs for metadata-only review. Never recreate a blind freeze from an annotated object.

The bundled adapter calls [Scanpy score_genes](https://scanpy.readthedocs.io/en/stable/api/generated/scanpy.tl.score_genes.html)
from the established annotation and Scanpy workflows. It uses sparse CSC, explicit X, seed 42,
50 controls per expression bin, 25 bins and ctrl_as_ref=False. Tested with Scanpy 1.12.6.
It excludes alias collisions, unresolved and conflicting positive genes and contradictory directions.
At least three informative features must be present and at least three panel genes detected across
the input. Site-specific panels require matching tissue. Specific markers must be represented where
defined. These are local coverage rules. A gene detected in one cell may still be absent in others.
Report ambiguous, unmeasured and undetected genes separately. Never interpret missing data as negative evidence.

Read comparison['s6'] for gaps, state and overlay panels, separate ::counter panels, software version,
catalog fingerprint and population summaries. Each summary averages cells by donor, donors by study,
then studies equally. Control genes are sampled from the supplied matrix. Scores are relative to that
input and cannot be read as probabilities or compared across separately scored datasets as absolute values.
Use return_scores=True only when the registered script also needs the cell-level table. It returns
(comparison, frame), with frame absent on dependency or legacy gaps. Save that table locally if needed.
No assignment, novelty claim or promotion follows from a score. A top candidate
cannot establish malignancy or exclude it. The bundled catalog contains only nonmalignant states.
Evaluate minority populations separately. Broad agreement can hide complete losses of rare groups.

## Project evidence and reversibility

The registry lives under results/discovery/RUN. frozen.json retains the independent findings. Each review-NAME.json records the frozen digest, reference digest and version, all candidate comparisons, source limitations and extension proposals. A repeated write with the same contents is safe. Any changed findings or interpretation need a new run or review ID respectively. Existing stored results remain untouched. The project brief and bra.py discovery --root PROJECT show status without starting scientific work. A missing or damaged record should be inspected before relying on it.

For automated proposals only, BRA applies its local three-gene convention to the intersection of the tested and discovered markers. Limited marker or orthogonal support can still inform expert review through the evidence record. This is a local heuristic, not a published validation standard.

If an existing evaluation is relevant, pass validation as a list of records with review set to a new name. Each record names local_id, frozen_sha256, result_id, studies, origins, assignment_features, test_features, reference_assigned, artifact_review and outcome. Use the same origin namespace for discovery and evaluation. Evidence that uses the same features for held-out assignment and testing is circular. Shared discovery features are disclosed because testing a frozen marker in a genuinely separate study is different from testing a marker that determined the test labels. Same-study contrasts remain descriptive. Keep contradictory outcomes visible.

A candidate extension needs a declared blind discovery, an unmatched multi-marker observation, no observed cross-study reversal and support from a separate registered assessment with disjoint origins and assignment/test features, reference_assigned false and artifact_review clear. Outcomes are supports, contradicts or inconclusive. The records describe supplied evidence. They cannot certify hidden overlap, analyst blinding, artifact clearance, ontology coverage or novelty. Recheck original evidence and independent replication before any versioned adoption. Never edit the reference dictionary here.

Add discovery_run, local_id and discovery_review to the existing evidence claim when relevant. Include taxonomy_id and taxonomy_version only for an actual reference comparison. Use provenance impact with discovery:RUN:LOCAL_ID to trace dependent claims. Keep the separate outcome-blinding requirements for survival work.

## Phase 11 development comparisons (software_only)

Keep the existing discovery default. In an authorized benchmark, pass
`refine=True` to discover or discover_and_freeze for an experimental nested
comparison. For matched comparisons reuse the unchanged global output with
`refine_populations(matrix, genes, studies, donors, parents, findings)`.
Use the original row and gene order. Pass fixed=True for resolution 1 alone.
Within each parent, Scanpy rebuilds variable features, PCA and neighbors once.
Leiden uses seeds 42/43/44 at each resolution (0.5, 1, 2), stopping at the
first nontrivial split with minimum pairwise adjusted Rand index 0.8 and
at least two study-qualified donors per seed-42 child. These are development
settings, not biological criteria. Donor presence does not establish replication.
Use distinct biological IDs within each study and check cross-study duplication.
Parent boundaries cannot be corrected in this comparison. Preserve the original
run and inspect donor imbalance, technical effects and continuous variation.

The separate stable_children=True sensitivity experiment uses minimum best
Jaccard overlap of 0.8 across repeats for individual children. Residual cells
stay together with an empty marker list. Do not interpret them as a new state.
This variant reduced coverage in both pilot datasets. Keep it out of routine use.

After freeze, experimental_competition in population reconciliation shows the
strongest states per ID prefix. It ranks by informative genes distinct among
eligible groups, then specific overlaps, then informative overlap count.
Distinct means relative to the eligible alternatives in this scope only.
Cross-group ties and shared-only evidence abstain. Countermarkers flag review.
A restricted lineage comparison cannot exclude alternatives outside its scope.
Neither the leader nor its rank is a calibrated prediction. Preserve original
comparisons, independent evidence status and unresolved local IDs.

For public benchmark records use bra_partition_review.compare_frozen with the
baseline key freeze, row IDs, donors, author groups, pinned catalog and tissue.
Each record contains payload and its bra_records.digest as sha256. The baseline
payload includes cell_order (digest of row IDs), labels and findings. Variants
include the parent record hash as parent, row-aligned labels and findings.
Use the single-study transfer_control separately on log-normalized expression
with no shared fitted preprocessing. Keep study-specific mappings and absent
classes explicit. Never pass author groups to discovery.

## Cross-study comparisons after freeze

For multi-study population harmonization search the packs first. If they lack coverage,
report the gap and use `bra.py method cellhint` for eligible comparisons. Include
`cell_ids=` in discover_and_freeze to retain row order hashes. Use one record per study.
Reuse existing shared coordinates when appropriate. With independently fitted spaces
or missing row keys, preserve the original findings and explain the comparison gap.
Never reconstruct a missing frozen order from author labels. Keep CellHint's relation
table and review flags, including unmatched rows. Shared coordinates make this a
descriptive comparison. Keep external evaluation cohorts out of the fit.

In approved benchmark scripts, bra_transfer.control takes row-normalized or log-normalized
source and target data in identical gene order. Use study-qualified source donors after
resolving duplicate participants. Its SGD logistic comparison holds out 20% of source
donors for calibration and never uses target labels. Run with balanced=False and True
on the same input. Bind the same cell_order and gene_hash digests to both outputs,
then use compare_controls to flag changes. Retain broad local IDs and all alternatives.
The calibrated score describes source data only. Require an independent reliability
assessment in the intended setting before using any score as a decision threshold.

Use malignancy_audit for benchmark comparators only. OUT means withheld. Keep unresolved
tumor cells separate. For a malignancy question, consult the matched evidence and
existing infercnv, copykat_scevan or numbat modules subject to eligibility. Record
independent DNA or pathology support where available. Preserve disagreements. Never
infer malignancy or normality from tissue of origin, CellHint, a tumor label on the
sample, or abstention. Avoid using a CNV-derived label as independent proof of the
same CNV procedure.

## Transfer diagnostics in 0.7.0-rc.1

Use bra_transfer.audit_predictions on frozen benchmark records with cell IDs, comparator
codes and biological donor IDs in the original order. Reserve ? for unknown and OUT for a
withheld candidate. Keep MAL separate for malignant comparators. Counts and errors remain
visible even if a predicted class has no matching comparator. Report exact results before
any coarser sensitivity analysis. Report missing class-specific estimates, donor support,
coverage and errors in each direction. A score threshold here is a reporting setting only.
The pair_control comparison uses separate binary fits on the same source training split.
It cannot reuse baseline confidence. It has no automatic assignment authority.
doctor.reference_scorer reports Scanpy availability in the active interpreter without importing it.
BRA_TAXONOMY_SCORER is a legacy diagnostic only. No external scorer is loaded or required.

## Paired genomic evidence

For a cancer identity question use existing registered paired data after discovery. Do not open clone
assignments in the discovery node. Use study-qualified donor and cell IDs during discovery and review.
With the same authorized annotation call, add the following input when curated same-cell evidence exists.

```python
comparison = bra_discovery.reconcile(
    root, run_id, review="paired", catalog=pinned_path,
    genomic_inputs=dict(cell_ids=cell_ids, donor_ids=donor_ids, labels=labels,
                        sources=paired_sources, rna_calls=independent_rna_calls))
```

The optional score_inputs argument can be used alongside genomic_inputs. Omit rna_calls when
there is no independently frozen RNA prediction. Use malignant, normal or withheld only. Do not use
the genomic observations being evaluated to create the RNA candidates. Keep both calls and
genomic inputs as pinned review dependencies. An older freeze lacking donor_order still supports
its previous uses. Never backfill missing bindings from reference results.

For each source provide assay (paired_scDNA or paired_targeted_genotype), origin (accession and
comparator definition), rows and the previously recorded bra_records.digest(rows) in sha256.
Each row contains cell, donor, boolean qc_pass and evidence. Only literal true passes. Use tumor_clone
for a specifically supported tumor clone, host_control for a positively supported host comparator,
precursor or multihit_clone for those narrower observations and unresolved otherwise. Missing calls,
low coverage and wild type at a single locus cannot establish host identity. Dose, clonality,
germline status and assay limitations require context. RNA-inferred CNV, transfer scores and bulk
genomics can inform review separately. They do not meet this same-cell contract.

The adapter checks declared row hashes and alignment. The study's assay definitions and QC require
review. It does not call variants, verify patient identity or independently authenticate sources.
Read comparison['genomics']['populations'] for counts. Multiple distinct observations for a cell
are flagged as conflict for review. rna_discordance overlaps the clone or host count. Never add
it to population size. Use bra_malignancy.genomic_review for the aligned local evidence table
inside the same registered review. Never assign the entire population from a subset of cells.

## Lineage and activity

For MYL.MDM.ifn1_antiviral, DEN.CD2.ifn_activated, FIB.ACT.ifn_response and END.CAP.lipid_transport,
the original scores measure activity. Review the linked identity:: columns from the pinned
catalog independently. These scores share an assay and can share genes. Never multiply them,
interpret them as probabilities or infer ancestry. Check missing identity panels, nearest
alternatives and countermarkers. Preserve the neutral population when the evidence disagrees.

## Comparing dendritic cells with monocytes and macrophages

After independent discovery, inspect s6.dc_comparison when both interpretations are
plausible. In lung or colon the S6 adapter returns contrast::DEN_vs_monocyte_macrophage
when all seven identity panels score against the fitted reference. Higher ranks favor
dendritic cells within this comparison. Ignore the column for unrelated lineages.
Review cDC1, cDC2, pDC, migratory DC, monocyte and macrophage panels separately.
The contrast cannot distinguish dendritic subtypes, resolve DC3, establish a cutoff
or provide calibrated probabilities. Preserve discordance. Missing features, a changed
catalog or an unsupported tissue give a gap with no substitute assignment.

For separate single-cell DNA and bulk DNA cohorts use bra_malignancy.profile_concordance
on aligned autosomal copy-number tables within a cancer type. Rows are unique intervals
on the same genome build, columns are donor IDs and values are numeric copy states.
Report the shared bin count and ties. This checks patient matching only. Never broadcast
patient purity or DNA profiles as evidence for a cell in genomic_review.
