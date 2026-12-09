# Pipeline Documentation

**Owner:** Member 2, Data Sources & Ingestion
**Branch:** `main`

## 1. Purpose

This document describes how the raw Olist data reaches the Bronze layer and how we verify that it arrived complete and unchanged. Bronze keeps the data exactly as received from the source: no cleaning, no type changes, no renaming.

## 2. Data source

| Item | Value |
|---|---|
| Dataset | Olist Brazilian E-Commerce Public Dataset |
| Link | https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce |
| License | CC BY-NC-SA 4.0 (verify on the Kaggle page) |
| Format | 9 CSV files |
| Details | `data/README.md`, `docs/data/data_contract.md` |

## 3. Bronze location

- Storage account: `stretaildatalake01` (ADLS Gen2)
- Container: `retail-data`
- Folders: `01-raw/<group>/` (sales, products, customers, stores, pending). Full mapping in `docs/data/data_contract.md`, section 6.
- Path pattern: `abfss://retail-data@stretaildatalake01.dfs.core.windows.net/01-raw/<group>/<file>.csv`
- Next layers: `02-processed/` (Silver), `03-curated/` (Gold, published), `04-quarantine/`, `05-audit/`

Synapse reaches the storage through its Managed Identity. The validation script runs from a local machine and uses a SAS token or an Azure login. **No token is ever committed to GitHub or written in any file in this repository.**

## 4. Files and expected row counts

| File | Expected rows |
|---|---|
| olist_customers_dataset.csv | 99,441 |
| olist_geolocation_dataset.csv | 1,000,163 |
| olist_order_items_dataset.csv | 112,650 |
| olist_order_payments_dataset.csv | 103,886 |
| olist_order_reviews_dataset.csv | 99,224 |
| olist_orders_dataset.csv | 99,441 |
| olist_products_dataset.csv | 32,951 |
| olist_sellers_dataset.csv | 3,095 |
| product_category_name_translation.csv | 71 |

Expected counts come from the profiling of the original Kaggle files (`docs/data/data_profiling_report.md`).

## 5. How ingestion was done

The 9 files are downloaded from Kaggle by the notebook `notebooks/11_ingest_from_source.ipynb` (using `kagglehub`) and copied unchanged to `01-raw/<group>/`. For each file the notebook records the row count, size and SHA-256 in `05-audit/ingestion/batch_date=<batch>/run_id=<run>`. The notebook runs as the first activity of `pl_retail_end_to_end` (section 12). Member 2 verifies the result with notebook 00 (section 6). Before 2026-12-09 the files were uploaded manually by Member 4; those files were used for the earlier runs in section 8.

`kagglehub` is installed on the pool, not by the notebook: `%pip` and `%conda` are disabled inside a pipeline run, so the first attempt at the activity failed with `MagicUsageError: %pip magic command is disabled`. The package comes from a `requirements.txt` on `sparkretail` (section 12), and the notebook cell that used to install it now only imports it.

## 6. Validation

There are two validators: a local script and a Synapse notebook.

**Script:** `pipelines/ingestion/validate_ingestion.py`

For each of the 9 files the script reads the file, counts the rows, compares the count with the expected value, and writes a JSON log.

**Run locally** (on the original CSV files):

    python pipelines\ingestion\validate_ingestion.py --mode local --path <folder with the CSV files> --batch-date <YYYY-MM-DD>

**Run against Bronze on Azure:**

    pip install azure-storage-blob azure-identity
    $env:AZURE_SAS = "<token, shared privately>"     # or sign in with: az login
    python pipelines\ingestion\validate_ingestion.py --mode cloud --batch-date <YYYY-MM-DD>

The current batch is `2026-01-01`. The script exits with code 1 if any file is not `SUCCESS`.

**Statuses**

| Status | Meaning |
|---|---|
| SUCCESS | Row count equals the expected count |
| MISMATCH | Row count differs from the expected count |
| FAILED | The file could not be read (missing file, permissions, connection) |

**Notebook:** `notebooks/00_validate_ingestion.ipynb`

The notebook runs on the Synapse Spark pool and checks the 9 files in `01-raw`: each file is present, is not empty, has the expected row count, and has the columns listed in `docs/data/source_schema.md`. It writes a PASS/FAIL table to `05-audit/data_quality/ingestion_validation/batch_date=<batch>` and stops with an error if any check fails.

## 7. Ingestion log

Each run of the script writes `pipelines/ingestion/ingestion_log_<run_id>.json`, with one record per file:

| Field | Description |
|---|---|
| run_id | UTC timestamp of the run |
| file | File name |
| source | Data source |
| mode | `local` or `cloud` |
| expected_rows | Expected row count |
| actual_rows | Row count found |
| status | SUCCESS, MISMATCH or FAILED |
| checked_at_utc | Time of the check |
| batch_date | Batch key (`YYYY-MM-DD`), must equal `BATCH_DATE` in the Silver notebooks |
| group | Group folder under `01-raw/` |
| location | Path inside the container (cloud mode) |

## 8. Latest results

| Run | Mode | Files | Result |
|---|---|---|---|
| 20261123T151436Z | local (old script version) | 9 | 9 SUCCESS |
| 20261129T130437Z | local (new script) | 9 | 9 SUCCESS |
| notebook 00, 2026-11-29 18:13 UTC | cloud (`01-raw/`, Synapse) | 9 | 37 checks PASS, 0 WARN, 0 FAIL |
| pipeline run `04a10cef`, 2026-12-04 | cloud (Synapse pipeline, first activity is notebook 00) | 9 | Activity Succeeded |
| `11_ingest_from_source`, 2026-12-09 | cloud (Synapse) | 9 | 9 COPIED |
| pipeline run `0304779c`, 2026-12-09 | cloud (Synapse pipeline, first activity is the ingest notebook) | 9 | 8 activities Succeeded |

The local runs confirm that the original files match the profiling numbers. The notebook run confirms that the files in Bronze match the original files: all 9 are present and not empty, all row counts equal the expected values, and all headers match `source_schema.md`. Evidence: the log files in `pipelines/ingestion/` and the screenshots `00_validation_summary.png`, `00_validation_checks.png`, `00_validation_session.png` and `pipeline_run_monitor.png` in `docs/run_results/`.

| Plan | Actual | Reason / status |
|---|---|---|
| Ingestion Pipeline: Synapse Copy Data activity | Spark notebook using `kagglehub`, run as the first activity of `pl_retail_end_to_end` | The Copy Data activity was not used. A notebook was chosen because the source is a Kaggle dataset, not a Synapse-supported connector. Orchestration of all stages in one Synapse pipeline (Phase 7) is done, see section 12. |
| Upload by Member 2 | Automated by the ingest notebook | Manual upload by Member 4 is no longer needed. Member 2 verifies the result with notebook 00. |
| Ingestion metadata in `05-audit/ingestion/` | `05-audit/ingestion/` (as planned); notebook 00 results in `05-audit/data_quality/ingestion_validation/`, script logs in `pipelines/ingestion/` | Matches the plan. The validation results are kept in a separate folder. |


## 10. Known limitations

- The script verifies row counts only. The notebook also checks presence, size and headers. The ingest notebook records a SHA-256 per file, but nothing compares it against the Kaggle original yet.
- Re-running the script or the notebook is safe: they only read data and never modify Bronze.
- `order_reviews` contains multi-line comments. The script reads it with pandas, which handles them correctly. When reading it in Spark, use `multiLine=True`.

## 11. Open items

- [x] Closed on 2026-12-04: the Phase 7 pipeline runs validation (notebook 00) but no ingestion step. Ingestion stays a manual upload followed by validation. See section 12; run `04a10cef` on 2026-12-04 completed with all 7 activities Succeeded.
- [x] Closed 2026-12-08, first successful run 2026-12-09 (`0304779c`): ingestion is automated by the ingest notebook, so manual upload is no longer required.

## 12. Orchestration pipeline (Phase 7)

Added 2026-12-04, updated 2026-12-08, updated 2026-12-09. `pl_retail_end_to_end` in workspace `synapse-retail-mwd` runs the stages in order with On-success links: `11_ingest_from_source`, `00_validate_ingestion`, `02_bronze_to_silver`, `03_data_quality`, `04_silver_to_gold`, `05_gold_reconciliation_tests`, `06_business_insights`, `07_pipeline_health`. It is triggered by hand; there is no schedule.

- Parameters: `ENTITY = orders` and `BATCH_DATE = 2026-01-01` on notebooks 02 and 03, the only activities with a parameters cell. The other notebooks use their built-in defaults, which point at the same batch.
- Activity labels are the notebook names with spaces in place of underscores, for example `02 bronze to silver` for `02_bronze_to_silver`, which is how Studio names an activity added from a notebook. Each activity's notebook reference carries the exact file name. The exported definition is in `pipelines/pl_retail_end_to_end.json`. The export was refreshed on 2026-12-09 from the Code view of the pipeline in Synapse Studio and contains the 8 activities, `11 ingest from source` first. Its `lastPublishTime` still reads 2026-12-05T14:51:21Z, because the Code view did not update that field; it is not the time of the 2026-12-09 publish.
- Correction 2026-12-05: the `ENTITY` parameter key on activities 02 and 03 had a space after it until this date, so the name did not match the parameter cell and the value was not passed; both notebooks ran on their own default, which is the same value, `orders`. The key was corrected in the workspace and published on 2026-12-05, and the exported definition records `lastPublishTime` 2026-12-05T14:51:21Z. Run `04a10cef` on 2026-12-04 is unaffected: the value the activity passes and the notebook default are identical, so the data cannot differ. The pipeline was not re-run after the correction.
- Notebook 01 is not part of the pipeline. Its Part 2 is local pandas code, marked "Not for running on Synapse", that reads CSVs from a folder on a local machine; a pipeline runs the whole notebook, so 01 fails in pipeline mode with FileNotFoundError. Its profiling output for this batch already exists in `05-audit` from the manual full run.
- Spark settings on every activity: pool `sparkretail`, Small driver and executors, 4 vCores and 28 GB as shown in the activity settings in Synapse Studio, dynamic allocation with 1 to 2 executors, as recorded in `pipelines/pl_retail_end_to_end.json`. The 28 GB is the activity-level figure; the pool node itself is Small at 4 vCores and 32 GB.
- Re-running is safe: writes replace only the `batch_date` partition, and Gold is overwritten with deterministic keys (ADR 0003).
- The ingest activity takes `BATCH_DATE = 2026-01-01` and `PIPELINE_RUN_ID = @pipeline().RunId`.
- The ingest notebook needs internet access for `kagglehub` and write access to `01-raw` through the Managed Identity. If the download fails, the pipeline stops at the first activity.
- Pool packages, added 2026-12-09: `%pip` and `%conda` are disabled inside a pipeline run, so `kagglehub` is installed on `sparkretail` instead of from the notebook. A `requirements.txt` containing `kagglehub` is uploaded in Synapse Studio under Manage > Apache Spark pools > sparkretail > Packages, and saved; that starts the system job `SystemReservedJob-LibraryManagement`, and when it completes the pool restarts and new sessions have the library. The first attempt, run `70707f3c` on 2026-12-08, failed in `11 ingest from source` with `errorCode 6002`, `MagicUsageError: %pip magic command is disabled`.

Runs so far:

| Run | Date | Result |
|---|---|---|
| `5054ed65` (first attempt) | 2026-12-04 | Failed at notebook 01 (Part 2 local pandas code, FileNotFoundError). 01 was removed from the pipeline afterwards. |
| `04a10cef-fd6e-4d24-8866-43ac9b012da1` | 2026-12-04 | Succeeded. All 7 activities: 00 3m33s, 02 1m48s, 03 1m48s, 04 2m4s, 05 2m4s, 06 1m33s, 07 1m34s (about 14.5 minutes end to end). |
| `70707f3c-88a2-458d-a17e-a338f84256ed` | 2026-12-08 | Failed. `11 ingest from source` stopped after 3m49s with `errorCode 6002`, `MagicUsageError: %pip magic command is disabled` (`failureType UserError`). No other activity ran. Cause and fix: the pool packages bullet above. |
| `0304779c-5e77-41a7-9fad-390c36178ad0` | 2026-12-09 | Succeeded. All 8 activities: 11 4m18s, 00 1m48s, 02 1m18s, 03 1m48s, 04 2m19s, 05 1m48s, 06 1m33s, 07 1m33s. Run started 00:17:49 and the last activity finished 00:34:18 (Monitor local time), 16m29s end to end. |

Cost: the pipeline object itself costs nothing and there is no new always-on resource. The cost of a run is the Spark session time on `sparkretail`, which auto-pauses after 5 idle minutes. The per-activity-run orchestration charge applies on top; the workspace resource itself shows 0.02 USD in Cost analysis for December 2026 to date, which is consistent with that charge but too small to derive a unit price from. Measured spend is tracked in `docs/cost_report.md`.
