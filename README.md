# sql/ - Synapse Serverless SQL (Data Serving layer) - Member 6A

Logical warehouse over the Gold Parquet files in `03-curated/` (batch `2026-01-01`). No data is copied into SQL:
external tables read the Parquet files in place. Pool: **Built-in** (serverless) of `synapse-retail-mwd`.
No Dedicated SQL Pool is created (project decision).

## Run order (Synapse Studio > Develop > SQL script > Connect to: Built-in)
| # | File | Use database | Creates |
|---|------|--------------|---------|
| 1 | `01_database_setup.sql` | step 1: `master`; then `retail_dw` | DB `retail_dw`, master key, credential `cred_workspace_identity`, schemas `ext` / `bi` |
| 2 | `02_external_data_source.sql` | `retail_dw` | `ds_gold_curated` -> `.../retail-data/03-curated` |
| 3 | `03_external_file_formats.sql` | `retail_dw` | `ff_parquet_snappy` |
| 4 | `04_external_tables.sql` | `retail_dw` | `ext.fact_sales`, `ext.dim_date`, `ext.dim_product`, `ext.dim_customer`, `ext.dim_store` |
| 5 | `05_views.sql` | `retail_dw` | `bi.vw_fact_sales`, `bi.vw_dim_*` (what Power BI reads) |
| 6 | `06_analytical_queries.sql` | `retail_dw` | nothing (6 business queries, run one by one) |

Then run `tests/sql_validation_checks.sql` (all rows PASS) and fill `tests/test_sql_results.md`.

## Before running
- Gold already exists in `03-curated/{fact_sales,dim_product,dim_customer,dim_store,dim_date}/` (`docs/dimensional_model_documentation.md`, section 7).
- Access: the workspace managed identity and the team already hold *Storage Blob Data Contributor* (`docs/security.md`).
- `01`: the master-key password is generated at run time. Nothing to type, nothing to commit.
- Before `04`, confirm the Parquet schema once per folder (command in the header of `04`).
- If Studio complains about `GO`, run each block between `GO` lines separately.

## Design notes
- `Dim_Customer` has one row per `customer_unique_id` and **no** `customer_id` column.
- Views keep Gold column names (snake_case) and add: `year_month`, `year_quarter` (dim_date), `customer_region` / `store_region` (derived from the Brazilian state code), `sales_with_freight` (fact).
- DB collation is BIN2 (case-sensitive): `category` is normalised so `unknown` and `Unknown` become one `Unknown`.
- Unknown member rows (key `-1`) are kept; Gold currently has 0 fact rows pointing to them.
- A store is a seller, revenue = item price (decisions 1 and 2 in the dimensional model documentation).

## Power BI (Member 6B)
Server `synapse-retail-mwd-ondemand.sql.azuresynapse.net` | Database `retail_dw` | Import mode | read only `bi.vw_*`.
