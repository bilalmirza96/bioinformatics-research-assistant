# Kang 2018 fixture: source and terms

Public metadata of GSE96583 (Kang et al., "Multiplexed droplet single-cell RNA-sequencing using natural genetic
variation", Nature Biotechnology 2018, PMID 29227470, GEO series field `!Series_pubmed_id`). Batch 2: PBMCs of 8
lupus donors, cultured 6 hours with or without IFN-beta; both conditions from every donor (paired).

Only metadata was downloaded. The count matrices (`GSE96583_RAW.tar`, `GSM*.mtx.gz`) were never fetched.

## Files downloaded (2026-12-02, two parallel streams, HTTPS from the GEO FTP site)

| File | URL | Bytes | SHA-256 | Used for |
|---|---|---|---|---|
| `GSE96583_batch2.total.tsne.df.tsv.gz` | https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96583/suppl/GSE96583_batch2.total.tsne.df.tsv.gz | 756342 | `1d57e72e92ca8695250e88cc0f1c3fa8c0be1175d974f8b427c58f1274dc6c09` | per-droplet donor, condition, cell type and singlet call |
| `GSE96583_series_matrix.txt.gz` | https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96583/matrix/GSE96583_series_matrix.txt.gz | 2538 | `23965f8eaa9e269e9f74da5a8125b23747973d70b9ee7fd0dfd587447f545cd1` | sample accessions, `stimulated with` field, one lane per condition |

Neither download is stored in this repository. The series matrix holds the submitter's contact details, and the
fixture needs only the derived table. To rebuild, download the first file and run
`python3 -I build_fixture.py <path>`; the script refuses a file whose SHA-256 differs.

## What the metadata says (read on 2026-12-02)

- Series matrix: GSM2560248 "batch 2 control" (`stimulated with: none (control)`), GSM2560249 "batch 2 stim
  (IFN-beta)" (`stimulated with: IFN-beta for 6hrs`); `subject status: SLE patient`; one 10x lane per condition.
- Cell table: 29,065 droplets with columns `ind` (8 donors), `stim` (`ctrl`, `stim`), `cell` (the authors'
  cell-type label) and `multiplets` (`singlet` 24,679; `doublet` 3,169; `ambs` 1,217).
- Kept: 24,673 droplets called `singlet` with a cell-type label (6 singlets have the label `NA`).

## Files here

| File | Made by | Content |
|---|---|---|
| `contrast_table.csv` | `build_fixture.py` | 16 rows: 8 donors x (ctrl, stim); cells per cell type after the authors' own singlet and cell-type labels |
| `intake.json` | `build_fixture.py` | the 16 samples; the raw file is named with its SHA-256 but is not in the repository (the intake gate warns, I4) |
| `question.json`, `design.json` | hand | a valid exploratory `perturbation_response` question and a paired pseudobulk design. They are test inputs; no analysis was run and DESeq2 was not executed |
| `broken/contrast_table.csv` | `build_fixture.py` | the same table without donor 1039's stimulated sample, and with `site` set to `site_A` for control and `site_B` for stimulated. The `site` values are made up for the test |

Facts the fixture keeps on purpose:
- `batch` is the 10x lane, and the lane equals the condition in the real study. The valid design records this
  in `contrast_exceptions`, so the contrast check passes with a C3 warning instead of hiding it.
- `site` is `UCSF` for every sample (one level, so the check ignores it). `regimen` is empty.
- `timepoint` in the question is `unknown`: the stimulation is ex vivo and the series matrix gives no in-vivo
  treatment timing. The controlled list has no "not applicable" value.
- Donor 1016 gives about half of the CD8 T cells (C4 warning in the stimulated group).

## Terms

GEO records are public and NCBI places no restriction on their use; submitters may hold rights in their data,
and NCBI asks users to cite the original study (https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html). This
fixture stores only counts of cells per donor, condition and cell type derived from the authors' metadata.
Cite Kang et al. 2018 when the fixture is described.
