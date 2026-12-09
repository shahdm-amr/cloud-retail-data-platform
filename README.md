<div align="center">

<img src="assets/banner_3d.svg" alt="Cloud Retail Data Platform" width="100%"/>

![Azure](https://img.shields.io/badge/Microsoft_Azure-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)
![Synapse](https://img.shields.io/badge/Synapse_Analytics-5B8CFF?style=for-the-badge)
![PySpark](https://img.shields.io/badge/PySpark-E25A1C?style=for-the-badge&logo=apachespark&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Status](https://img.shields.io/badge/Gold_layer-published_and_verified-2EA44F?style=for-the-badge)
[![CI](https://github.com/shahdm-amr/cloud-retail-data-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shahdm-amr/cloud-retail-data-platform/actions/workflows/ci.yml)

**[Overview](#overview) · [Architecture](#architecture) · [Layers](#layers) · [Dataset](#dataset) · [Star schema](#star-schema) · [Design choices](#design-choices) · [Run evidence](#run-evidence) · [How to run](#how-to-run)**

**Start here: [Run evidence](#run-evidence) · [Power BI dashboard](powerbi/README.md) · [Business insights](docs/insights.md) · [Data contract](docs/data/data_contract.md) · [Cost report](docs/cost_report.md) · [Design decisions](docs/adr/README.md)**

<img src="assets/stats_3d.svg" alt="Project stats" width="100%"/>

</div>

<a id="overview"></a>
<img src="assets/h_overview.svg" alt="Overview" width="100%"/>

End-to-end data engineering project on Microsoft Azure. The Olist Brazilian e-commerce dataset lands as raw CSV files in an ADLS Gen2 data lake, is profiled and transformed into a governed Silver layer with PySpark on Azure Synapse Analytics, and is published as a Gold star schema in `03-curated`. Power BI reads the Gold layer through Azure Synapse serverless SQL.

Team project (DEPI), 6 members. Bronze, Silver and Gold are built and validated, and the Power BI dashboard is reconciled against Gold with SQL checks.

<a id="architecture"></a>
<img src="assets/h_architecture.svg" alt="Architecture" width="100%"/>

<img src="assets/flow_3d.svg" alt="Data flow from Olist CSV through Bronze, Silver and Gold" width="100%"/>

<img src="assets/architecture_3d.svg" alt="Azure architecture diagram" width="100%"/>

- **Storage:** ADLS Gen2 account `stretaildatalake01` (hierarchical namespace on), container `retail-data`, resource group `rg-retail-data-platform` (Poland Central).
- **Zones:** `01-raw` (Bronze), `02-processed` (Silver, parquet), `04-quarantine` (rejected records with reason codes), `05-audit` (profiling, reconciliation and data-quality results), `03-curated` (Gold star schema, parquet).
- **Compute:** Synapse workspace `synapse-retail-mwd`, Spark pool `sparkretail` (Small, auto-pause after 5 minutes).
- **Orchestration:** the Synapse pipeline `pl_retail_end_to_end` runs `11_ingest_from_source` first, then notebooks 00 and 02 to 07 in order, so a run starts from the Kaggle source. It is triggered by hand, with no schedule. First run 2026-12-04: all 7 activities Succeeded. First run with the ingest activity 2026-12-09: all 8 activities Succeeded. Details: `pipelines/pipeline_documentation.md`, section 12.
- **Access:** the workspace managed identity holds Storage Blob Data Contributor on the container. No account keys or SAS tokens are stored in this repository.
- **Serving:** serverless SQL database `retail_dw` (views in schema `bi` over the Gold tables), read by a Power BI report in Import mode. This serverless database is the default serving layer: external tables sit over the Gold Parquet files in `03-curated`, and it costs nothing when idle. The same 5 Gold tables are also physically loaded into a dedicated SQL pool `sqlpoolretail` (DW100c) as the warehouse layer; the pool is kept paused, so it bills nothing while idle (ADR 0010). Scripts are in `sql/`, the report is in `powerbi/`.
  
<a id="layers"></a>
<img src="assets/h_layers.svg" alt="Layers" width="100%"/>

<img src="assets/layers_3d.svg" alt="Bronze, Silver and Gold layers" width="100%"/>

Silver conventions (`docs/data/silver_data_contract_en.md`):

- Grain of the fact tables is the order item. Dim_Customer is keyed on `customer_unique_id`. The stores dimension comes from sellers.
- IDs are never case-changed. Silver tables are partitioned by `batch_date`.
- 775 orders without items are kept in Silver `orders` (Gold excludes them).
- A missing product category becomes `unknown` (610 products at source).
- `geolocation` and `order_reviews` are out of scope and are not processed (`ALLOW_PENDING` stays `False`).
- The open decisions of the data contract were closed on 2026-12-03 by recording what the code does. No code was changed (`docs/data/data_contract.md`, section 7).

<a id="dataset"></a>
<img src="assets/h_dataset.svg" alt="Dataset" width="100%"/>

Olist Brazilian E-Commerce Public Dataset (Kaggle): 9 CSV files, about 100k orders (2016-2018). License CC BY-NC-SA 4.0. The full files are not in this repository; they come from Kaggle and live in `01-raw/`. File list and expected row counts: `data/README.md`.

<a id="star-schema"></a>
<img src="assets/h_star.svg" alt="Star schema" width="100%"/>

<img src="assets/star_3d.svg" alt="Gold layer star schema" width="100%"/>


<a id="design-choices"></a>
<img src="assets/h_design.svg" alt="Design choices" width="100%"/>

| Decision | Why |
|---|---|
| **Grain is the order item** | One row per item is the most detailed grain the data supports and keeps products and sellers per row. The 775 orders with no items stay in Silver and are excluded later in Gold. |
| **Rejected rows go to quarantine, not deletion** | Every Bronze row ends in exactly one place, Silver or Quarantine (`Input = Valid + Rejected`), with a `rejection_reason` code. |
| **Idempotent writes with a `batch_date` partition** | Re-running a batch overwrites only that partition, so repeated runs never duplicate data. |
| **Quality gates stop the run on FAIL** | A FAIL breaks a contract rule and stops the run. A WARN (for example, 9 zero-value payments) is reported without rejecting rows. |
| **Managed Identity, no keys or SAS tokens** | No secret exists in notebooks or in this repository. |
| **Bronze is read-only** | Raw files stay the source of truth and any batch can be re-run. |
| **Separate audit zone** | Ingestion validation, profiling, reconciliation and quality results are written to `05-audit` per entity and batch. |

<a id="run-evidence"></a>
<img src="assets/h_evidence.svg" alt="Run evidence" width="100%"/>

Results at a glance (all values come from the documents in the right column):

| Result | Value | Source |
|---|---|---|
| Source files, active entities | 9 CSV files, 7 active entities | `data/README.md`, `docs/run_results/README.md` |
| Rejected rows, latest Silver run (2026-11-29) | 0 | `docs/run_results/README.md` |
| Data-quality checks, latest run | all PASS, 1 WARN (in `order_payments`) | `docs/run_results/README.md` |
| Gold `fact_sales` rows | 112,108 | `docs/dimensional_model_documentation.md` |
| Revenue and freight in Gold | R$ 13,496,408.43 and R$ 2,241,259.09 | `docs/insights.md`, `powerbi/tests/test_sql_results.md` |
| Distinct orders, average order value | 98,205 orders, R$ 137.43 | `powerbi/tests/test_sql_results.md` |
| Power BI dashboard vs Gold (2026-12-03) | 5 of 5 SQL checks match | `powerbi/tests/test_sql_results.md` |
| Azure spend, resource group (2026-12-05 reading) | 3.72 USD for December to date, budget 20 USD | `docs/cost_report.md` |

Latest full run (2026-11-29, batch `2026-01-01`): all 7 active entities processed end to end, rejected = 0 everywhere, all data-quality checks PASS, one WARN (9 zero-value payments in `order_payments`). Screenshots below are from `docs/run_results/` (00 covers the 9 source files; 01 to 03 show the `orders` entity).

Gold (2026-11-30, batch `2026-01-01`): notebook `04_silver_to_gold.ipynb` built the star schema into `03-curated` (`fact_sales` 112,108 rows, 0 rows pointing to an Unknown dimension key) and `05_gold_reconciliation_tests.ipynb` passed all checks: `fact_sales` row count equals the Silver `order_items` of non-canceled orders (112,108; Silver has 112,650 items in total, the difference being the 542 items of canceled orders), revenue 13,496,408.43 and freight 2,241,259.09 match Silver.

Serving layer (2026-12-03): five SQL checks were run in Synapse serverless SQL (`retail_dw`, schema `bi`) and all match the Power BI dashboard: revenue R$ 13.50M, freight 2.24M, 98,205 orders, average order value 137.43. Queries and results: `powerbi/tests/test_sql_results.md`.

Orchestration (2026-12-04): the pipeline `pl_retail_end_to_end` ran notebooks 00 and 02 to 07 in order and all 7 activities Succeeded (run `04a10cef-fd6e-4d24-8866-43ac9b012da1`, about 14.5 minutes). Details: `docs/run_results/README.md` and `pipelines/pipeline_documentation.md`.

Slowly changing dimensions (2026-12-08): `notebooks/09_scd_type2_dimensions.ipynb` built Type 2 versions of `dim_product`, `dim_customer` and `dim_store` on an isolated path (`06-tmp/scd2`), leaving published Gold untouched. Version 1 reproduced the production dimension counts (32,952 product, 96,097 customer, 3,096 store), the merge created 8 versions, and the fact total stayed at 13,496,408.43. Design: `docs/dimensional_model_documentation.md` section 8; ADR 0012.

Streaming ingestion (2026-12-08): `notebooks/10_streaming_ingestion.ipynb` ingested 2,000 order items as two files of 1,000 into `06-tmp/stream`, with a checkpoint that carried the batch sequence across a restart. 2,000 rows were written with 0 duplicated business keys, and 243,217.90 of revenue written equals 243,217.90 staged. The pipeline and Gold stay batch. Details: `docs/streaming.md`; ADR 0013.

Failure alerting (2026-12-08): an Azure Monitor metric alert emails the project owner when a pipeline run ends Failed. It was created and verified end to end on 2026-12-08, and it reads the platform metric, so it also catches a run that fails before the health check runs. Details: `docs/monitoring.md` sections 9 to 16; ADR 0011.

Orchestration with automated ingestion (2026-12-09): the pipeline started with `11_ingest_from_source`, which downloaded the 9 Olist files from Kaggle to `01-raw`, then ran notebooks 00 and 02 to 07. All 8 activities Succeeded in 16m29s (run `0304779c-5e77-41a7-9fad-390c36178ad0`). `kagglehub` is installed on the pool from a `requirements.txt`, because `%pip` is disabled inside a pipeline run. Details: ADR 0008, amendment 2026-12-09, and `docs/run_results/README.md`.

<img src="assets/pipeline_run_3d.svg" alt="Synapse pipeline run" width="100%"/>

<img src="assets/dashboard_3d.svg" alt="Power BI dashboard" width="100%"/>

<img src="assets/evidence_3d.svg" alt="Synapse run evidence" width="100%"/>

<a id="how-to-run"></a>
<img src="assets/h_run.svg" alt="How to run" width="100%"/>

Prerequisites (Azure portal, resource group `rg-retail-data-platform`):

1. Storage account `stretaildatalake01` (ADLS Gen2) with container `retail-data`.
2. Synapse workspace `synapse-retail-mwd` and Spark pool `sparkretail`.
3. Role assignment: the workspace managed identity holds Storage Blob Data Contributor.
4. The 9 Olist CSV files in `01-raw/<group>/`. The pipeline's first activity, `11_ingest_from_source`, downloads them from Kaggle, so a manual upload is only needed if that step is skipped.
5. The notebooks from `notebooks/` imported into Synapse Studio and attached to `sparkretail`, and `kagglehub` in the pool's packages (Manage > Apache Spark pools > sparkretail > Packages), which the ingest notebook needs.

<img src="assets/pipeline_3d.svg" alt="Notebook run order" width="100%"/>

| Parameter | Meaning | Current value |
|---|---|---|
| `ENTITY` | Entity to process, one per run | `orders`, `order_items`, `order_payments`, `customers`, `products`, `sellers`, `product_category_translation` |
| `BATCH_DATE` | Batch identifier for `batch_date=` partitions | `2026-01-01` |
| `ALLOW_PENDING` | Keep `False`: `geolocation` and `order_reviews` are out of scope | `False` |
| `ABFSS_ACCOUNT`, `ABFSS_CONTAINER` | Storage account and container | `stretaildatalake01`, `retail-data` |

<a id="security"></a>
<img src="assets/h_security.svg" alt="Validation and security" width="100%"/>

- `pipelines/ingestion/validate_ingestion.py` checks per-file row counts of the 9 CSVs against `data/README.md` and writes a JSON log per run. Local setup: `pip install -r requirements.txt` (`pandas`; the two `azure-*` packages are only needed for `--mode cloud`). Tests: `pip install pytest pandas`, then `python -m pytest tests -q`.
- No secrets in this repository. Cloud access runs through the Synapse managed identity. Details: `docs/security.md`.
- Budget `retail-budget` (20 USD/month, resource group scope, email alerts at 50, 80 and 100 percent) notifies but does not cap spend. The Spark pool auto-pauses after 5 idle minutes.
- Spend is tracked in `docs/cost_report.md`. The latest reading is 3.72 USD for December 2026 to date at resource group scope (2026-12-05, actual cost); 2.00 USD of it is the dedicated SQL pool resumed for about 1.3 hours for the 2026-12-04 load run, and the pool is paused again. The earlier 10.98 USD was the full November 2026 total read on 2026-12-01, so it is a month total and not comparable with the month-to-date figure.
- GitHub Actions runs read-only checks on every push and pull request: notebooks are valid JSON, the ingestion script compiles and no notebook or script holds a machine-specific path, the three pytest suites in `tests/` pass (55 tests: schema, data quality, ingestion validator), no secrets, README links and assets exist (`.github/workflows/ci.yml`).

Documentation:

- [Data contract](docs/data/data_contract.md), [Silver data contract](docs/data/silver_data_contract_en.md), [data dictionary](docs/data/data_dictionary.md), [source schema](docs/data/source_schema.md) and [profiling report](docs/data/data_profiling_report.md).
- [Data lineage](docs/lineage.md): Bronze to Silver to Gold flow, notebooks, paths and keys, with diagrams.
- [Business insights](docs/insights.md): five queries over the Gold tables, with results.
- [Cost report](docs/cost_report.md): Azure spend, cost drivers and controls.
- [Pipeline monitoring and alerting](docs/monitoring.md): how to check the health of a batch, and the Azure Monitor alert that emails the owner when a pipeline run fails.
- [Pipeline documentation](pipelines/pipeline_documentation.md): ingestion validation and the Synapse orchestration pipeline `pl_retail_end_to_end`.
- [Reports](reports/data_quality_report.md): the data-quality report for the 7 active entities; [execution report](reports/execution_report.md): what was built and executed, in order, with the recorded result and evidence of each run.
- [Incremental loading](docs/incremental_loading.md): how batches are handled today and a design for incremental loads (not implemented).
- [Streaming ingestion](docs/streaming.md): what the streaming demo does, what its checkpoint proves, and what a real deployment would take.
- [Power BI report](powerbi/README.md): dashboard on the Gold star schema, with model notes and QA checks. SQL reconciliation results: [test results](powerbi/tests/test_sql_results.md).
- [Architecture decision records](docs/adr/README.md): the main design decisions and their reasons.
- [Security overview](docs/security.md), [dimensional model](docs/dimensional_model_documentation.md) and [run results](docs/run_results/README.md).
- [Permissions matrix](infrastructure/permissions_matrix.md): which identity holds which role on which Azure resource, and why each is the minimum.
- [Resource inventory](infrastructure/resource_inventory.md): the Azure resources that exist, their names and the recorded state of each.
- [Configuration template](infrastructure/configuration_template.md): the values to fill when the environment is rebuilt.
- [Roadmap](docs/planning/roadmap.md), [team responsibilities](docs/planning/team_responsibilities.md) and [working agreements](docs/planning/working_agreements.md): the phases and their status, who owns what, and the rules the team works by.
- [Environment screenshots](docs/screenshots/README.md): the Azure portal screenshots and every identifier removed from them.
- [Release notes](docs/release_notes.md): what each release contains.
- [Delta Lake demo](notebooks/08_delta_lake_demo.ipynb): a Delta copy of Gold `fact_sales` with `OPTIMIZE ... ZORDER BY (date_key)` and its history; production Gold stays Parquet (ADR 0009).
- [SCD Type 2 demo](notebooks/09_scd_type2_dimensions.ipynb): every version of the three source-backed dimensions kept with its dates, on an isolated path, with the fact and the verified totals unchanged; production Gold stays Type 1 (ADR 0012).
- [Streaming demo](notebooks/10_streaming_ingestion.ipynb): new files ingested as micro-batches from a folder on the same lake, with a checkpoint that carries the batch sequence across a restart; the pipeline and Gold stay batch (ADR 0013).
- [Dedicated pool load](sql/07_dedicated_pool_load.sql): the CTAS load of the 5 Gold tables into `sqlpoolretail`, which stays paused (ADR 0010).

Repository layout:

```
.github/workflows/                  CI: read-only repository checks
assets/                             README images
data/sample/                        first 100 rows of each source CSV
docs/                               data contract, dictionary, security, run evidence, lineage, insights, cost report, ADRs
docs/planning/                      roadmap, team responsibilities and working agreements
docs/run_results/                   run screenshots and the record of what each one shows
docs/screenshots/                   Azure environment screenshots and the identifiers removed from them
infrastructure/                     Azure resource inventory, configuration template and permissions matrix
notebooks/                          Synapse notebooks 00 to 10
pipelines/                          pipeline documentation (ingestion and orchestration)
pipelines/ingestion/                ingestion validation script and JSON run logs
powerbi/                            Power BI report, screenshot and QA checks
reports/                            data-quality report and execution report
sql/                                SQL scripts: serverless database, external tables, bi views, queries, checks, dedicated pool load
tests/                              pytest suites: schema, data quality, ingestion validator
```

<a id="status"></a>
<img src="assets/h_status.svg" alt="Status" width="100%"/>

<img src="assets/status_3d.svg" alt="Project status" width="100%"/>
