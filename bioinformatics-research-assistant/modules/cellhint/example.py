# BRA module (own; code from https://cellhint.readthedocs.io/en/latest/cellhint.harmonize.html)
# MIT, retrieved 2026-12-15. DOI 10.1016/j.cell.2023.11.026
# Use only after freezing local labels. X_shared contains jointly aligned coordinates.
def compare(adata):
    import cellhint
    return cellhint.harmonize(adata, dataset="study", cell_type="local_id",
                              use_rep="X_shared", random_state=42, reannotate=True)
