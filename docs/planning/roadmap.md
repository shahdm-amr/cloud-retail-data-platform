# Implementation Roadmap

Planned durations come from the kickoff plan (three weeks target). Actual dates are taken from `docs/run_results/README.md`. Status is as of 2026-12-06.

## 1. Phases

| Phase | Planned | Status | Evidence |
|---|---|---|---|
| 0. Project kickoff | Day 1 | Done | Repository, folder structure, roles, `README.md` |
| 1. Dataset selection and data understanding | Day 1 to 2 | Done | `docs/data/` (dictionary, schema, profiling report, data contract); fact grain: one row per order item |
| 2. Azure infrastructure setup | Day 1 to 3 | Done | `stretaildatalake01` (ADLS Gen2), `synapse-retail-mwd`, Spark pool `sparkretail`, managed identity; `docs/security.md` |
| 3. Ingestion: sources to Bronze | Day 2 to 3 | Done, with a deviation | 9 files in `01-raw/<group>/`; notebook 00 run on 2026-11-29: 37 checks PASS |
| 4. Bronze to Silver: cleaning and data quality | Day 3 to 4 | Done | Full run of 7 entities on 2026-11-29: 451,535 input rows, 451,535 valid, 0 rejected, all checks PASS, 1 WARN |
| 5. Silver to Gold: dimensional modeling | Day 4 to 5 | Done | Gold published 2026-11-30: `fact_sales` 112,108 rows, 0 Unknown keys; reconciliation PASS |
| 6. Synapse serverless SQL | Day 5 to 6 | Done | `retail_dw`, `bi.vw_fact_sales`; Check 1 matches Gold on 2026-12-04 |
| 7. Pipeline orchestration | Day 6 | Done | `pl_retail_end_to_end`, run `04a10cef`, 7 activities Succeeded on 2026-12-04 (`pipelines/pipeline_documentation.md`, section 12) |
| 8. Power BI dashboard | Day 6 to 7 | Done | `powerbi/` |
| 9. Monitoring, security and final testing | Day 7 | Done | `docs/monitoring.md`, `docs/security.md`, `docs/cost_report.md`, `infrastructure/permissions_matrix.md` |
| 10. Documentation and final delivery | Day 7 | In progress | Done: `reports/data_quality_report.md`, `reports/execution_report.md`, `tests/`, `infrastructure/permissions_matrix.md`, `pipelines/pl_retail_end_to_end.json`. Pending: `infrastructure/resource_inventory.md` |

## 2. Decisions from the kickoff plan

| Decision | Outcome |
|---|---|
| Dataset | Olist Brazilian E-Commerce (Kaggle). It has no stores, so the store dimension is built from sellers and documented as an assumption. |
| Warehouse implementation | Synapse serverless SQL with external tables and views. A dedicated SQL pool was added later as an extension. |
| Azure subscription | Azure for Students. The first Spark attempt hit a zero quota; the Spark pool was later available. |
| Delta Lake | Kept optional, then added as a demo on a copy of Gold (`notebooks/08_delta_lake_demo.ipynb`, ADR 0009). |
| Budget limit | Budget alert `retail-budget`, 20 USD per month. It notifies but does not cap spend. |

## 3. Changes from the original plan

| Plan | Actual | Why |
|---|---|---|
| Ingestion with a Synapse Copy Data activity | Manual upload followed by validation (script and notebook 00); the orchestration pipeline starts at validation | No Copy Data activity was built. See `pipelines/pipeline_documentation.md`, section 9. |
| Notebook 01 inside the orchestration pipeline | Notebook 01 left out | Its Part 2 is local pandas code that fails on Synapse. Its output for this batch already exists in `05-audit` (ADR 0008). |
| Gold exposed only through serverless SQL | Serverless SQL plus a dedicated SQL pool load | Extension; the pool is paused after use (ADR 0010, `docs/run_results/README.md`). |
| `docs/architecture/`, `docs/modeling/`, `docs/screenshots/` | Files kept in `docs/`, `docs/screenshots/` and `docs/run_results/` | Simpler layout; the README documents the actual paths. |
| Reviews and geolocation in scope | Out of scope | Not used in the star schema; gated by `ALLOW_PENDING = False`. |

## 4. Open items for final delivery

- [x] `reports/data_quality_report.md`
- [x] `reports/execution_report.md`
- [x] `tests/` (`tests/README.md` plus three suites, 55 tests)
- [x] `infrastructure/permissions_matrix.md`
- [ ] `infrastructure/resource_inventory.md`
- [x] Export of the Synapse pipeline definition (JSON) into `pipelines/pl_retail_end_to_end.json`
