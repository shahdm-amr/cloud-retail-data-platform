# Team Responsibilities

## 1. Team structure

The kickoff plan defined six roles (Members 1 to 6). During the project, the roles of Member 3 (infrastructure and security) and Member 4 (PySpark and data quality) were combined, and the role of Member 6 (SQL, BI and QA) was split in two. The team is still six people.

Other documents in this repository (notebooks, ADRs, the Silver data contract) use the original numbering. The table below maps it to the current roles.

| Current role | Original role | Name | Scope |
|---|---|---|---|
| Member 1 | Member 1 | Ahmed | Project lead and Azure architect |
| Member 2 | Member 2 | Shahd | Data sources and ingestion |
| Member 3+4 | Member 3 and Member 4 | Mawada | Azure infrastructure, security, PySpark processing and data quality |
| Member 5 | Member 5 | Abdullah | Data modeling and Gold |
| Member 6A | Member 6 (SQL part) | Salma | SQL warehouse layer |
| Member 6B | Member 6 (BI and QA part) | Amira | Power BI and testing |

Status below is as of 2026-12-06. "Pending" means the file is not in the repository yet.

## 2. Member 1: Project Lead and Azure Architect

**Responsibilities:** follow the architecture and keep the implementation aligned with it, keep names consistent across files, track progress against the roadmap, review work before merging, resolve conflicts between parts, run integration testing, and make sure the project can be run and explained end to end.

| Deliverable | Location | Status |
|---|---|---|
| Architecture diagram | `assets/architecture_3d.svg` | Done |
| Project README | `README.md` | Done |
| Execution report | `reports/execution_report.md` | Done |
| Planning documents | `docs/planning/` | Done |

## 3. Member 2: Data Sources and Ingestion Engineer

**Responsibilities:** choose the dataset, study it and its relationships, profile it, write the data dictionary and data contract, identify data problems, verify the upload to Bronze, and record ingestion metadata.

| Deliverable | Location | Status |
|---|---|---|
| Dataset source | `data/README.md`, `data/sample/` | Done |
| Data dictionary | `docs/data/data_dictionary.md` | Done |
| Data profiling report | `docs/data/data_profiling_report.md` | Done |
| Source schema | `docs/data/source_schema.md` | Done |
| Data contract | `docs/data/data_contract.md` | Done |
| Ingestion validation | `pipelines/ingestion/validate_ingestion.py`, `notebooks/00_validate_ingestion.ipynb` | Done |
| Ingestion documentation | `pipelines/pipeline_documentation.md` | Done |
| Synapse Copy Data pipeline | Not built | Deviation: files were uploaded by Member 3+4 and verified by notebook 00 (see `roadmap.md`) |

## 4. Member 3+4: Infrastructure, Security, PySpark and Data Quality

**Infrastructure and security:** create the resource group, ADLS Gen2 storage, containers and folders, the Synapse workspace and Spark pool, the managed identity and its role assignments, and follow Azure cost.

**Processing and data quality:** read from Bronze, profile with PySpark, clean and type the data, apply rejection rules with reason codes, deduplicate, write Silver as Parquet, keep rejected rows in quarantine, and reconcile `input = valid + rejected`.

| Deliverable | Location | Status |
|---|---|---|
| Azure resources and ADLS folder structure | `README.md` (architecture section), `docs/adr/0001-adls-gen2-medallion-zones.md` | Done |
| Spark pool configuration | `README.md`, `docs/adr/0006-small-spark-pool-auto-pause.md` | Done |
| Security documentation | `docs/security.md`, `docs/adr/0002-managed-identity-no-secrets.md` | Done |
| Cost report | `docs/cost_report.md` | Done |
| Permissions matrix | `infrastructure/` | Done |
| Infrastructure documentation and resource inventory | `infrastructure/resource_inventory.md` | Done |
| PySpark notebooks | `notebooks/01_data_profiling.ipynb`, `02_bronze_to_silver.ipynb`, `03_data_quality.ipynb` | Done |
| Silver data and Silver data contract | `02-processed/`, `docs/data/silver_data_contract_en.md` | Done |
| Quarantine data | `04-quarantine/` | Done: no rows were rejected in the current batch |
| Validation results | `docs/run_results/README.md` | Done |
| Data quality report | `reports/data_quality_report.md` | Done |
| Python tests | `tests/` | Done |
| Insights, pipeline health, Delta, SCD and streaming notebooks | `notebooks/06_business_insights.ipynb`, `notebooks/07_pipeline_health.ipynb`, `notebooks/08_delta_lake_demo.ipynb`, `notebooks/09_scd_type2_dimensions.ipynb`, `notebooks/10_streaming_ingestion.ipynb`, `notebooks/README.md` | Done |
| Environment screenshots | `docs/screenshots/` | Done |
| Pipeline definition export | `pipelines/pl_retail_end_to_end.json` | Done |

## 5. Member 5: Data Modeling and Gold Engineer

**Responsibilities:** design the star schema, set the fact grain, build `Fact_Sales` and the four dimensions with surrogate keys, check referential integrity, compute sales measures, and reconcile the Gold totals with Silver.

| Deliverable | Location | Status |
|---|---|---|
| Star schema diagram | `docs/star_schema_diagram.png` | Done |
| Dimensional model documentation | `docs/dimensional_model_documentation.md` | Done |
| Modeling notebook | `notebooks/04_silver_to_gold.ipynb` | Done |
| Gold Parquet tables | `03-curated/` | Done |
| Reconciliation results | `notebooks/05_gold_reconciliation_tests.ipynb`, `docs/run_results/README.md` | Done |

## 6. Member 6A: SQL Engineer

**Responsibilities:** create the serverless SQL database, external data source, file formats, external tables and views over Gold, and write the analytical queries.

| Deliverable | Location | Status |
|---|---|---|
| SQL setup, external tables and views | `sql/01_database_setup.sql` to `sql/05_views.sql` | Done |
| Analytical queries | `sql/06_analytical_queries.sql` | Done |
| Dedicated pool load (extension) | `sql/07_dedicated_pool_load.sql`, `docs/adr/0010-dedicated-sql-pool-warehouse.md` | Done |
| Regional revenue reference query | `sql/regional_revenue_check.sql` | Done |

## 7. Member 6B: BI and QA Engineer

**Responsibilities:** connect Power BI to the SQL layer, design the dashboard, compare query results with Gold, and document the test results.

| Deliverable | Location | Status |
|---|---|---|
| Power BI dashboard | `powerbi/retail_sales_dashboard.pbix`, `powerbi/dashboard_screenshot.png` | Done |
| Power BI documentation | `powerbi/README.md` | Done |
| Testing documentation | `powerbi/tests/test_sql_results.md`, `sql/sql_validation_checks.sql` | Done |
| Power BI data model image | `powerbi/data_model_view.png` | Done |

## 8. Project-level documents

| Document | Location | Status |
|---|---|---|
| Architecture decision records | `docs/adr/` | Done |
| Data lineage | `docs/lineage.md` | Done |
| Monitoring | `docs/monitoring.md` | Done |
| Business insights | `docs/insights.md` | Done |
| Incremental loading notes | `docs/incremental_loading.md` | Done |
| Streaming ingestion | `docs/streaming.md` | Done |
| Repository checks (CI) | `.github/workflows/ci.yml`, `docs/adr/0007-read-only-ci-checks.md` | Done |
| README images | `assets/` | Done |

## 9. Handoffs between members

| From | To | What is handed over |
|---|---|---|
| Member 2 | Member 3+4 | Data contract, source schema, data dictionary, profiling findings, validated raw files in `01-raw` |
| Member 3+4 | Member 5 | Clean Silver Parquet tables, quarantine records, reconciliation results |
| Member 5 | Member 6A | Gold Parquet tables in `03-curated/` and the star schema documentation |
| Member 6A | Member 6B | SQL views (`bi` schema) that Power BI reads, and the analytical queries |
| Member 3+4 | All | The Azure environment: storage, Synapse workspace, Spark pool and permissions |
| Member 1 | All | Architecture, naming consistency, review and integration testing |
