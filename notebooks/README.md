a# Notebooks

Eleven notebooks run the pipeline from the raw Olist CSV files to the Gold star schema, ten of them on the Synapse Spark pool. This page states the inputs, outputs and run steps for every one of them.

## Run order

1. `00_validate_ingestion.ipynb` checks the nine CSV files in `01-raw` for presence, size, row count and header, and stops on any FAIL.
2. `01_data_profiling.ipynb` profiles one entity from Bronze and compares it with `docs/data/data_profiling_report.md`. Part 2 of the file is the local pandas profiling that generated `docs/data/data_profiling_report.md` and `docs/data/source_schema.md`, and does not run on Synapse.
3. `02_bronze_to_silver.ipynb` applies the data contract to one entity: cleans it, sends rejects to quarantine with a reason code, writes Silver Parquet, and reconciles input = valid + rejected.
4. `03_data_quality.ipynb` runs the contract checks on Silver for one entity, prints the data-quality report text, and fails on any FAIL.
5. `04_silver_to_gold.ipynb` builds the star schema into `03-curated`: Fact Sales plus Dim Product, Dim Customer, Dim Store and Dim Date, each with its Unknown member.
6. `05_gold_reconciliation_tests.ipynb` tests Gold against Silver: keys, grain, referential integrity, row and money reconciliation, and nulls.
7. `06_business_insights.ipynb` runs five read-only business queries over Gold and prints the tables recorded in `docs/insights.md`.
8. `07_pipeline_health.ipynb` reads the audit results of notebooks 00, 02 and 03 and prints one status per entity for the batch.
9. `08_delta_lake_demo.ipynb` shows Delta Lake, `OPTIMIZE` and Z-ordering on a copy of Fact Sales under `06-tmp`, without touching production Gold.
10. `09_scd_type2_dimensions.ipynb` shows slowly changing dimension Type 2 on the three source-backed dimensions, under `06-tmp/scd2`, without touching production Gold. Run by hand, not in the pipeline.
11. `10_streaming_ingestion.ipynb` shows streaming ingestion from a folder on the same lake, with a checkpoint that survives a restart, under `06-tmp/stream`. Run by hand, not in the pipeline.

## Inputs and outputs

| Notebook | Inputs | Outputs | Runs on |
|---|---|---|---|
| 00 | The 9 CSV files in `01-raw/<group>/` | PASS/FAIL table, audit Parquet in `05-audit/data_quality/ingestion_validation/batch_date=<batch>`, markdown report | sparkretail |
| 01 | `01-raw` CSV for `ENTITY`; Part 2 reads the 9 CSVs from `OLIST_RAW_DIR` or `data/raw/` | Profiling summary in `05-audit/data_quality/profiling/entity=<entity>/batch_date=<batch>`; Part 2 writes `docs/data/data_profiling_report.md` and `docs/data/source_schema.md`, locally only | sparkretail, Part 2 local |
| 02 | `01-raw` CSV for `ENTITY` | Silver Parquet in `02-processed/<group>/<entity>/`, rejects in `04-quarantine/<group>/<entity>/`, reconciliation rows in `05-audit/data_quality/reconciliation/entity=<entity>/batch_date=<batch>` | sparkretail |
| 03 | Silver and quarantine for `ENTITY`, plus the reconciliation rows written by 02 | Check results in `05-audit/data_quality/results/entity=<entity>/batch_date=<batch>`, markdown report printed | sparkretail |
| 04 | Silver tables from `02-processed` for `BATCH_DATE` | `fact_sales`, `dim_product`, `dim_customer`, `dim_store`, `dim_date` as Parquet in `03-curated` | sparkretail |
| 05 | The 5 Gold tables from `03-curated`; Silver `sales/order_items` and `sales/orders` for the same batch | PASS/FAIL per check, a summary, and the Unknown-member count; no writes | sparkretail |
| 06 | The 5 Gold tables from `03-curated`, read only | Five result tables printed; no writes | sparkretail |
| 07 | Audit results of 00, 02 and 03 for `BATCH_DATE` | One status row per entity, the WARN and FAIL detail, and an OVERALL verdict; no writes | sparkretail |
| 08 | `03-curated/fact_sales`, read only | Delta copy at `06-tmp/delta_demo/fact_sales`, active file counts before and after `OPTIMIZE`, Delta history | sparkretail |
| 09 | Silver `sales/orders`, `products/products`, `products/product_category_translation`, `customers/customers`, `stores/sellers` for `BATCH_DATE`; `03-curated/fact_sales`, read only | `dim_product`, `dim_customer` and `dim_store` with their versions under `06-tmp/scd2/`, and one printed line per assertion | sparkretail |
| 10 | Silver `sales/order_items` for `BATCH_DATE`, read only | The stream's output at `06-tmp/stream/orders_items`, its checkpoint at `06-tmp/stream/checkpoint`, one row per micro-batch at `06-tmp/stream/batches`, and one printed line per assertion | sparkretail |

## How to run

- Attach the notebook to the Apache Spark pool `sparkretail` (Small, 4 vCores / 32 GB, automatic pausing after 5 idle minutes). In Synapse Studio: Develop, open the notebook, Attach to, `sparkretail`.
- Set the parameters in the first code cell. Notebooks 00, 01, 02, 03 and 07 use `ABFSS_ACCOUNT` and `ABFSS_CONTAINER`; notebooks 04, 05, 06, 08, 09 and 10 use `STORAGE_ACCOUNT` and `CONTAINER`. Both pairs hold the same two values, `stretaildatalake01` and `retail-data`.
- Set `BATCH_DATE` to the batch being run (`2026-01-01` for the recorded run) and, in notebooks 01, 02 and 03, `ENTITY` to the entity being processed.
- Notebooks 01, 02 and 03 run once per entity: orders, order_items, order_payments, customers, products, sellers, product_category_translation. Notebook 02 skips an entity whose batch is already processed and reconciled unless `FORCE_RERUN = True`.
- Access goes through the Synapse workspace managed identity, so no key, no SAS token and no secret sits in any notebook.
- Stop the Spark session when you are done (toolbar button; notebook 06's last cell releases its cache and then tells you to stop the session), so the pool pauses.

## Continuous integration

Nothing in `notebooks/` runs in CI, and it cannot: CI has no lake credentials (ADR 0007) and no Spark runtime, since the workflow installs only pytest and pandas. What the workflow checks on every push is that every notebook is valid JSON in the notebook format, that the Python scripts compile and no notebook or script holds a machine-specific path, that the pytest suites pass, that no secret is committed, and that the README links and assets exist.

## Conventions

- Silver, quarantine and audit writes are partitioned by `batch_date` and overwrite only that partition, so re-running a batch does not duplicate data.
- Each stage asserts its own result and fails the notebook when it is wrong: 00 on ingestion, 02 on reconciliation, 03 on a data-quality FAIL, 05 on Gold reconciliation.
- `05-audit` is written by 00, 01, 02 and 03, and read by 07.
