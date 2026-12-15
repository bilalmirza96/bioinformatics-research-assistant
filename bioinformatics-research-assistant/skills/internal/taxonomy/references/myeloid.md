# When a macrophage label is too broad

Reviewed 2026-12-15 against local functional_taxonomy.json 0.5.3. This is a mapping example only.

The record MYL.RTM.perivascular_interstitial includes the source string “Macrophage” among its aliases.
Its recorded parent is CL:0000235. The broad name alone cannot distinguish this candidate from other
macrophage states. Keep the supplied identity. Leave the finer state unresolved. Preserve the Stanford
and TAM mappings separately. The raw TAM relation is related.

[Guimarães et al.](https://pubmed.ncbi.nlm.nih.gov/38972873/) is the catalog's cited source for RTM_Int.
Figures 4e and 5i support the source population and FOLR2 expression. Exact equivalence remains unverified.
[Nalio Ramos et al.](https://pubmed.ncbi.nlm.nih.gov/35325594/) report perivascular FOLR2-positive
macrophages in human breast cancer (peer_reviewed, abstract). This supports plausibility in that setting.
It cannot establish localization or developmental origin in a different organ.

For a liver metastasis, consider a resident liver macrophage as an alternative. A single FOLR2 signal
cannot decide the mapping. Compare the original population definitions and available multi-gene evidence
if finer naming matters. A location claim requires evidence of location. Confidence in an assignment
remains unknown without sample evidence.
