PASTE BLOCK for docs/run_results/README.md
Replace the whole existing section that starts with "## Pipeline run (pl_retail_end_to_end)"
and ends with the pipeline_canvas.png table row (lines 108 to 117 of the current file).
Paste the text below in its place. Everything above and below that section stays as it is.

--- BEGIN PASTE ---

## 11 - Ingest from source

Run scope: `notebooks/11_ingest_from_source.ipynb` as the first activity of the pipeline, batch date `2026-01-01`.

Result: the 9 Olist CSV files were downloaded from Kaggle with `kagglehub` and copied to `01-raw/<group>/`, with the row count, size and SHA-256 of each file written to `05-audit/ingestion/`. The notebook's last cell fails if any file is not `COPIED`, and the activity Succeeded, so all 9 files were copied for this run. Notebook 00 ran next and passed.

There is no screenshot of this notebook on its own; its per-file output is in the Monitor activity run output of `11 ingest from source` for run `0304779c`, and the audit table is in the lake under `05-audit/ingestion/batch_date=2026-01-01/`.

## Pipeline run (pl_retail_end_to_end)

Run scope: the whole pipeline, all 7 activities, batch date `2026-01-01`.

Run ID `04a10cef-fd6e-4d24-8866-43ac9b012da1`, 2026-12-04, triggered by hand. All 7 activities Succeeded: notebooks 00 and 02 to 07.

| Screenshot | What it shows |
|---|---|
| `pipeline_run_monitor.png` | Monitor view of run `04a10cef-fd6e-4d24-8866-43ac9b012da1` (2026-12-04): all 7 activities Succeeded (00, 02 to 07) |
| `pipeline_canvas.png` | Designer canvas of `pl_retail_end_to_end`: the 7 Notebook activities (00, 02 to 07) linked On-success |

## Pipeline run with the ingest activity (2026-12-09)

Run scope: the whole pipeline, all 8 activities, batch date `2026-01-01`, starting from the Kaggle source instead of a manual upload.

Run ID `0304779c-5e77-41a7-9fad-390c36178ad0`, 2026-12-09, triggered by hand. Started 00:17:49 and the last activity finished 00:34:18 (Monitor local time), 16m29s end to end. All 8 activities Succeeded.

| Activity | Start | Duration |
|---|---|---|
| 11 ingest from source | 00:17:49 | 4m18s |
| 00 validate ingestion | 00:22:07 | 1m48s |
| 02 bronze to silver | 00:23:56 | 1m18s |
| 03 data quality | 00:25:14 | 1m48s |
| 04 silver to gold | 00:27:03 | 2m19s |
| 05 gold reconciliation tests | 00:29:23 | 1m48s |
| 06 business insights | 00:31:11 | 1m33s |
| 07 pipeline health | 00:32:45 | 1m33s |

| Screenshot | What it shows |
|---|---|
| `pipeline_run_ingest_20261209.png` | Monitor view of run `0304779c-5e77-41a7-9fad-390c36178ad0` (2026-12-09): all 8 activities Succeeded, with the start time and duration of each |

The first attempt at this run, `70707f3c-88a2-458d-a17e-a338f84256ed` on 2026-12-08, stopped in the first activity after 3m49s: `errorCode 6002`, `MagicUsageError: %pip magic command is disabled`, `failureType UserError`, target `11 ingest from source`. `%pip` is disabled inside a pipeline run by design, so `kagglehub` is now installed on the pool from a `requirements.txt` and the notebook's install cell only imports the package. See ADR 0008, amendment 2026-12-09, and `pipelines/pipeline_documentation.md`, section 12.

--- END PASTE ---
