# Run Results

Evidence of successful runs on Azure Synapse (Spark pool `sparkretail`).

Scope: entity `orders` unless a section says otherwise, batch date `2026-01-01`.

Section numbers follow the notebook numbers. There is no section 06 or 07 because notebooks 06 and 07 have no screenshot of their own: their results are copied into `docs/insights.md` (notebook 06) and `docs/monitoring.md` (notebook 07), and both ran as activities in the pipeline run shown in `pipeline_run_monitor.png`. Section 09 is the dedicated SQL pool load (`sql/07_dedicated_pool_load.sql`), not a notebook. Notebooks 09 and 10 have no numbered section here either: they write only under `06-tmp/`, and their run records are the two sections at the end of this page.

## 00 - Validate Ingestion

Run scope: entity `orders`, batch date `2026-01-01`.

Result: 37 checks passed, 0 warnings, 0 failures. All 9 of 9 expected files are present, and the row counts match the contract.

| Screenshot | What it shows |
|---|---|
| `00_validation_session.png` | Notebook notes and parameters |
| `00_validation_checks.png` | PASS table, job execution succeeded |
| `00_validation_summary.png` | Ingestion Validation Report with 37 PASS and the row count table |

## 01 - Data Profiling

Run scope: entity `orders`, batch date `2026-01-01`.

Result: 99,441 rows and 8 columns profiled. All referential integrity checks returned 0 violations. Orders without items: 775, which matches the data contract. The profiling output is saved to the Audit layer.

| Screenshot | What it shows |
|---|---|
| `01_orders_session.png` | Parameters and Spark session start |
| `01_orders_schema_sample.png` | Row and column count, schema and sample rows |
| `01_orders_integrity_checks.png` | Referential integrity checks and the saved profile |

![00 validation summary](00_validation_summary.png)
![01 integrity checks](01_orders_integrity_checks.png)

## 02 - Bronze to Silver

| File | What it shows |
|------|---------------|
| `02_orders_session.png` | Spark session started and the notebook parameters |
| `02_orders_reconciliation.png` | Row counts: input = 99,441, valid = 99,441, rejected = 0 |
| `02_orders_rejections.png` | Rejection reason distribution (empty, because no rows were rejected) |

## 03 - Data Quality

| File | What it shows |
|------|---------------|
| `03_orders_session.png` | Spark session started and the notebook parameters |
| `03_orders_quality_report.png` | Data Quality Report: all checks PASS (schema, nulls, unique key, foreign key, rejected % under threshold) |

## 02 and 03 - All Active Entities (summary)

Run scope: all 7 active entities, batch date `2026-01-01`, Spark pool `sparkretail` on Azure Synapse. The detailed screenshots above and below cover `orders`; this table summarizes the full run.

Reconciliation rule (contract section 11): input rows = valid rows + rejected rows. No row is dropped silently.

| Entity | Input rows | Valid rows (Silver) | Rejected rows (Quarantine) | Data quality verdict |
|--------|-----------:|--------------------:|---------------------------:|----------------------|
| orders | 99,441 | 99,441 | 0 | PASS |
| order_items | 112,650 | 112,650 | 0 | PASS |
| order_payments | 103,886 | 103,886 | 0 | PASS with 1 WARN |
| customers | 99,441 | 99,441 | 0 | PASS |
| products | 32,951 | 32,951 | 0 | PASS |
| sellers | 3,095 | 3,095 | 0 | PASS |
| product_category_translation | 71 | 71 | 0 | PASS |
| **Total** | **451,535** | **451,535** | **0** | **All PASS, 1 WARN** |

Input counts match the ingestion validation log `pipelines/ingestion/ingestion_log_20261129T130437Z.json` (expected rows = actual rows for every file).

### Warning

- `order_payments`: 9 rows have `payment_value = 0`. This is a WARN, not a FAIL: the contract allows zero as a non-negative value, so the rows are kept in Silver and reported for review.

### Pending entities

`geolocation` (1,000,163 rows) and `order_reviews` (99,224 rows) passed ingestion validation but are not processed into Silver. They are out of scope and gated behind `ALLOW_PENDING`.

## 04 - Silver to Gold

Run scope: batch date `2026-01-01`, production build on 2026-11-30. Gold is written to `03-curated/` by `notebooks/04_silver_to_gold.ipynb`.

Result: `fact_sales` has 112,108 rows, and 0 rows point to an Unknown dimension key (product, customer, store and date keys all 0).

| Screenshot | What it shows |
|---|---|
| `04_gold_build.png` | Notebook 04, Fact_Sales build cell: the four Unknown-key checks all 0 and `fact_sales rows: 112108` (run of 2026-11-30) |

## 05 - Gold Reconciliation

Run scope: batch date `2026-01-01`, `notebooks/05_gold_reconciliation_tests.ipynb` against the production Gold.

Result: every check PASS. `fact_sales` row count matches the Silver `order_items` of non-canceled orders (112,108), and revenue (13,496,408.43) and freight (2,241,259.09) match Silver to the cent.

| Screenshot | What it shows |
|---|---|
| `05_gold_reconciliation.png` | Notebook 05 summary: all checks PASS and "ALL CHECKS PASSED - Gold layer reconciles with Silver." (run of 2026-11-30) |

## Serverless SQL

Run scope: Check 1 (Core KPIs) from `powerbi/tests/test_sql_results.md`, run on 2026-12-04 on the Built-in serverless SQL pool, database `retail_dw`, view `bi.vw_fact_sales`.

Result matches Gold: revenue 13,496,408.43, freight 2,241,259.09, orders 98,205, average order value 137.43, items sold 112,108.

| Screenshot | What it shows |
|---|---|
| `sql_serverless_result.png` | Check 1 result row on the Built-in serverless pool, database `retail_dw`: "Query executed successfully" (2026-12-04) |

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
| `pipeline_canvas.png` | Designer canvas of `pl_retail_end_to_end` on 2026-12-04: the 7 Notebook activities (00, 02 to 07) linked On-success. This is the canvas before the ingest activity was added; the canvas after it was added is `pipeline_canvas_8_activities.png` in the 2026-12-09 section below |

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
| 05 gold reconciliation | 00:29:23 | 1m48s |
| 06 business insights | 00:31:11 | 1m33s |
| 07 pipeline health | 00:32:45 | 1m33s |

| Screenshot | What it shows |
|---|---|
| `pipeline_run_ingest.png` | Monitor view of run `0304779c-5e77-41a7-9fad-390c36178ad0` (2026-12-09): all 8 activities Succeeded, with the start time and duration of each |
| `pipeline_canvas_8_activities.png` | Designer canvas of `pl_retail_end_to_end` (2026-12-09): all 8 activities, `11 ingest from source` first, linked On-success to `00 validate ingestion` |

The first attempt at this run, `70707f3c-88a2-458d-a17e-a338f84256ed` on 2026-12-08, stopped in the first activity after 3m49s: `errorCode 6002`, `MagicUsageError: %pip magic command is disabled`, `failureType UserError`, target `11 ingest from source`. `%pip` is disabled inside a pipeline run by design, so `kagglehub` is now installed on the pool from a `requirements.txt` and the notebook's install cell only imports the package. See ADR 0008, amendment 2026-12-09, and `pipelines/pipeline_documentation.md`, section 12.

## 08 - Delta Lake demo

Run scope: `notebooks/08_delta_lake_demo.ipynb`, run on 2026-12-04 on `sparkretail` (Spark 3.5, Delta Lake 3.2 built in). The notebook reads Gold `03-curated/fact_sales`, writes a Delta copy to `06-tmp/delta_demo/fact_sales`, runs `OPTIMIZE ... ZORDER BY (date_key)` and prints `DESCRIBE HISTORY`. Production Gold is read only; see ADR 0009.

Result: the Delta copy has 112,108 rows and the counts match the source. `OPTIMIZE` compacted the 4 data files into 1 active file of 6,779,876 bytes; the history shows version 0 `WRITE` (112,108 rows) and version 1 `OPTIMIZE` (4 files removed, 1 added). The counts come from the Delta log; files removed by `OPTIMIZE` stay on disk until `VACUUM`.

| Screenshot | What it shows |
|---|---|
| `08_delta_optimize.png` | Section 3 output: "Active data files before OPTIMIZE: 4" and "Active data files after OPTIMIZE: 1" (run of 2026-12-04) |
| `08_delta_history.png` | Section 4 output: `DESCRIBE HISTORY` with version 1 `OPTIMIZE` (numRemovedFiles 4, numAddedFiles 1) and version 0 `WRITE` (112,108 rows) |

## 09 - Dedicated SQL pool warehouse load

Run scope: `sql/07_dedicated_pool_load.sql`, run on 2026-12-04 in Synapse Studio on the dedicated SQL pool `sqlpoolretail` (DW100c, Poland Central), database `retail_dw`. The script creates the external tables over the Gold Parquet in `03-curated` and copies the 5 tables into warehouse storage with CTAS. See ADR 0010.

Result: warehouse row counts equal the lake on all 5 tables (`fact_sales` 112,108; `dim_date` 775; `dim_product` 32,952; `dim_customer` 96,097; `dim_store` 3,096). Revenue (13,496,408.43) and freight (2,241,259.09) match Gold, the Unknown-key check returns 0, and all four foreign-key joins return 112,108 rows. The pool was paused in the same sitting, after one billed clock hour of DW100c.

| Screenshot | What it shows |
|---|---|
| `sqlpool_validation.png` | Validation output in the dedicated pool: the four foreign-key join counts, the 5 row counts, and the revenue and freight totals with the 0 Unknown-key check (2026-12-04) |
| `sqlpool_paused.png` | SQL pools page of the workspace: `sqlpoolretail` status Paused (2026-12-04) |

## Notebook 09 - SCD Type 2 demo (run record, no screenshot)

`notebooks/09_scd_type2_dimensions.ipynb`, run on 2026-12-08 on the Spark pool `sparkretail` against Silver batch `2026-01-01`. It writes only under `06-tmp/scd2/`, so it has no place in the numbered sections above.

| Section | What it printed |
|---|---|
| 2 | orders 99,441, products 32,951, category translation 73, customers 99,441, sellers 3,095, `fact_sales` 112,108 |
| 3 | business rows: product 32,951, customer 96,096, store 3,095 |
| 4 | change table, 9 rows: 5 products changed, 1 control product, 3 customers |
| 5 | PASS: `dim_product` 32,952, `dim_customer` 96,097, `dim_store` 3,096 |
| 6 | `dim_product` 5 keys changed, 32,957 rows, 32,952 current; `dim_customer` 3 keys changed, 96,100 rows, 96,097 current; `dim_store` 0 keys changed, 3,096 rows, 3,096 current; one current row per business key, dates tile, the Unknown row a single current row at version 0; the control product unversioned |
| 7 | product `bb50f2e236e5eea0100680137654686c`: version 1 `health_beauty` from 2026-01-01 to 2026-01-02, not current, version 2 `home_appliances` from 2026-01-02, current; the five changed products at 63,885.00, 54,730.20, 48,899.34, 46,916.51 and 42,938.66 in sales; PASS money 13,496,408.43 against version 1 and against the current versions |

The run stopped three times before every assertion passed. Each stop and its fix is part of the record:

1. Section 5 stopped at `dim_product` with 32,951 rows against 32,952 expected. The Unknown member was appended by unioning an empty frame, which adds no rows, so the count was one short in the dimension that ran first; the same helper builds all three. The row is now built from a one-row frame cast to the dimension's own column types.
2. Section 6 stopped with `SparkFileNotFoundException`. The merge read the demo path and overwrote it in one plan, so the overwrite deleted the directory the read still had to scan. The merged frame is now cached and counted before the write.
3. Section 6 then stopped with 0 changed keys against 5 expected. The changed keys were counted after the overwrite, so the count re-read the merged table, where those keys are no longer current. The count is taken before the write, and every check after the write reads the written table.

The design and the column semantics are in `docs/dimensional_model_documentation.md`, section 8, and the decision in ADR 0012.

## Notebook 10 - Streaming ingestion demo (run record, no screenshot)

`notebooks/10_streaming_ingestion.ipynb`, run on 2026-12-08 on the Spark pool `sparkretail` against Silver batch `2026-01-01`. It writes only under `06-tmp/stream/`, so it has no place in the numbered sections above.

| Section | What it printed |
|---|---|
| 2 | `order_items` 112,650; 2,000 events selected |
| 3 | file 1 1,000 rows, file 2 1,000 rows, 0 shared business keys |
| 5 | demo folders cleared under `06-tmp/stream`; file 1 staged, 1,000 rows visible; micro-batch 0 read 1,000 rows; PASS first run |
| 6 | file 2 staged, 2,000 rows visible; micro-batch 1 read 1,000 rows, only the new file, batch id 1; micro-batch 2 read 0 rows with nothing new; PASS restart and PASS restart with nothing new |
| 7 | PASS count 2,000 rows written against 2,000 staged; PASS duplicates 0 business keys written twice, 2,000 distinct keys; PASS money 243,217.90 written against 243,217.90 staged; audit table: batch 0 / 1,000, batch 1 / 1,000, batch 2 / 0 |

This was the one item of the five that ran clean on the first attempt, with no stops. The reason is worth keeping next to the three stops in the notebook 09 record: the logic was run on a local Spark session against a synthetic Silver frame, twice from the top, before it was handed over. That run settled three behaviours the notebook relies on (progress entries read as dicts, a restart continuing the batch sequence, and a start with nothing new producing a 0-row batch) and added a guard that batch-reads the landing folder before each stream start.

The design is in ADR 0013, the limits and the production path in `docs/streaming.md`, and what streaming does not change about the model in `docs/dimensional_model_documentation.md`, section 9.
