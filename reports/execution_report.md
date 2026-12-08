# Execution Report

What was built and executed for the Cloud Retail Data Platform, in the order it
happened, with the recorded result of each run and where the evidence lives.
Every date, run id and figure below is copied from a document already in this
repository, and each row names that document. Nothing is estimated, and no
result is reported here that is not recorded somewhere in the repository.

## 1. Scope

Source: 9 CSV files of the Olist Brazilian e-commerce dataset, 7 active entities
plus 2 pending. Target: an Azure data platform on an Azure for Students
subscription, built as Bronze, Silver, Gold, quarantine and audit zones.

Sources for this report: `docs/run_results/README.md`,
`pipelines/pipeline_documentation.md`, `docs/cost_report.md`, `docs/security.md`,
`docs/monitoring.md`, `docs/streaming.md`, `powerbi/tests/test_sql_results.md`,
`README.md`.

## 2. Environment at the time of the runs

| Item | Value | Source |
|---|---|---|
| Resource group | `rg-retail-data-platform`, Poland Central | `infrastructure/README.md` |
| Data lake | `stretaildatalake01`, ADLS Gen2, container `retail-data`, zones `01-raw` to `05-audit` | `infrastructure/README.md` |
| Analytics workspace | `synapse-retail-mwd` | `infrastructure/README.md` |
| Spark pool | `sparkretail`, Small, auto-pause after 5 idle minutes (ADR 0006) | `infrastructure/README.md` |
| Dedicated SQL pool | `sqlpoolretail`, DW100c, kept paused (ADR 0010) | `infrastructure/README.md` |
| Access | Managed identity, no keys or SAS tokens (ADR 0002) | `docs/security.md` |
| Budget | `retail-budget`, 20 USD monthly, email alerts only, created 2026-11-01 | `docs/security.md` section 3 |

## 3. Timeline of executed work

| Date | What was executed | Recorded result | Evidence |
|---|---|---|---|
| 2026-11-01 | Budget `retail-budget` created | 20 USD monthly, alerts at 50, 80 and 100 percent, notification only | `docs/security.md` section 3 |
| 2026-11-23 | Ingestion validation script, local mode, run `20261123T151436Z` | 9 of 9 files SUCCESS | `pipelines/ingestion/ingestion_log_20261123T151436Z.json`; pipeline documentation section 8 |
| 2026-11-29 | Ingestion validation script, local mode, run `20261129T130437Z` | 9 of 9 files SUCCESS | `pipelines/ingestion/ingestion_log_20261129T130437Z.json` |
| 2026-11-29, 18:13 UTC | Notebook 00, validate ingestion, on Synapse | 37 checks PASS, 0 WARN, 0 FAIL, all 9 files present | run results section 00 |
| 2026-11-29 | Notebooks 02 and 03 for all 7 active entities | 451,535 rows in, 451,535 valid, 0 rejected, all PASS with 1 WARN | run results, "02 and 03 - All Active Entities"; the date is the latest full run recorded in `README.md` |
| Date not stated in the source | Notebook 01, data profiling of `orders` | 99,441 rows, 8 columns, 0 referential integrity violations, 775 orders without items | run results section 01 |
| 2026-11-30 | Notebook 04, Silver to Gold, production build | `fact_sales` 112,108 rows, 0 rows pointing to an Unknown dimension key | run results section 04 |
| 2026-11-30 | Notebook 05, Gold reconciliation | every check PASS, revenue and freight match Silver to the cent | run results section 05 |
| 2026-12-03 | Five SQL checks in serverless SQL, database `retail_dw`, against the Power BI dashboard | 5 of 5 match | `powerbi/tests/test_sql_results.md`, run log |
| 2026-12-04 | Serverless SQL, Check 1, Core KPIs | revenue 13,496,408.43, freight 2,241,259.09, 98,205 orders, average order value 137.43, 112,108 items | run results, "Serverless SQL" |
| 2026-12-04 | Pipeline `pl_retail_end_to_end`, run `04a10cef` | all 7 activities Succeeded, about 14.5 minutes end to end | run results, "Pipeline run"; pipeline documentation section 12 |
| 2026-12-04 | Notebook 08, Delta Lake demo on a copy of Gold | 112,108 rows; `OPTIMIZE` compacted 4 files into 1 active file of 6,779,876 bytes | run results section 08 |
| 2026-12-04 | Dedicated SQL pool load, then paused in the same sitting | 5 warehouse tables match the lake, 2.00 USD for about one billed clock hour | run results section 09; `docs/cost_report.md` section 1 |
| 2026-12-05 | Cost reading, December to date | 3.72 USD of the 20 USD budget | `docs/cost_report.md` section 1 |
| 2026-12-05 | Pipeline parameter key corrected and published, `lastPublishTime` 14:51:21Z | the `ENTITY` key on activities 02 and 03 had a trailing space; the value passed and the notebook default are the same, so the data cannot differ; the pipeline was not re-run after the correction | pipeline documentation section 12 |
| 2026-12-08 | Azure Monitor metric alert `alert-retail-pipeline-failed` created and verified end to end | a temporary pipeline `pl-alert-test-fail` failed with `TestFailure`; the rule fired 1 Warning at 12:34 UTC and the action group `ag-retail-alerts` delivered the email at 12:34:22 UTC; the temporary pipeline was then deleted | `docs/monitoring.md` section 16; ADR 0011 |
| 2026-12-08 | Notebook 09, SCD Type 2 demonstration on the three source-backed dimensions, on an isolated path | version 1 reproduced the production dimension counts (32,952 product, 96,097 customer, 3,096 store), the merge created 8 versions, and the fact total stayed at 13,496,408.43 | `docs/run_results/README.md`, "Notebook 09"; `docs/dimensional_model_documentation.md` section 8 |
| 2026-12-08 | Notebook 10, streaming ingestion demonstration from a folder on the lake, on an isolated path | 2,000 events in two files of 1,000, batches 0 and 1 with 1,000 rows each and batch 2 with 0, 2,000 rows written, 0 duplicated business keys, 243,217.90 written against 243,217.90 staged | `docs/run_results/README.md`, "Notebook 10"; `docs/streaming.md` section 7 |

## 4. What the chain proves, end to end

Each step was executed and its result recorded:

1. Ingestion: 9 files present in Bronze, row counts equal to the contract, headers
   equal to `docs/data/source_schema.md` (37 checks).
2. Bronze to Silver: 451,535 rows read, 451,535 valid, 0 rejected, for 7 active
   entities. Reconciliation rule `input = valid + rejected` holds for every entity.
3. Silver to Gold: `fact_sales` at 112,108 rows, which equals the Silver
   `order_items` of non-canceled orders (112,650 items minus the 542 items of
   canceled orders). No fact row points to an Unknown dimension key.
4. Gold to serving: the serverless view in `retail_dw` returns the same revenue,
   freight, order count, average order value and item count as Gold, and the Power
   BI dashboard matches on all five checks.
5. Whole chain in one orchestrated run: pipeline `04a10cef` ran notebooks 00 and 02
   to 07 in order, and all 7 activities Succeeded.

## 5. Deviations from the plan, as recorded

- The Copy Data activity in the original plan was not built. Orchestration is done
  instead by `pl_retail_end_to_end`, and ingestion stays a manual upload followed
  by validation (pipeline documentation section 9).
- Upload was done by Member 4 instead of Member 2, agreed in the team, with
  Member 2 verifying the upload (pipeline documentation section 9).
- Ingestion metadata lives in `05-audit/data_quality/ingestion_validation/` and in
  `pipelines/ingestion/`, not in `05-audit/ingestion/` as planned (same section).
- Notebook 01 is not part of the pipeline: its Part 2 is local pandas code that
  fails in pipeline mode. Its profiling output for this batch already existed from
  the manual run (pipeline documentation section 12).

## 6. Corrections made during execution

- First pipeline attempt `5054ed65` failed at notebook 01 and notebook 01 was
  removed from the pipeline (pipeline documentation section 12).
- The `ENTITY` parameter key on activities 02 and 03 was corrected on 2026-12-05
  (section 12 of the same document).
- ADR 0008 records the pipeline decision, and ADR 0009 records why production Gold
  stays Parquet while the Delta work is shown on a copy. ADRs are never rewritten;
  a changed decision gets a new record (`docs/adr/README.md`).

## 7. Known limitations at the time of writing

- Validation compares counts, presence, size and headers, not file contents or
  checksums (pipeline documentation section 10).
- Two entities, `geolocation` and `order_reviews`, passed ingestion validation but
  are out of scope for Silver and are gated behind `ALLOW_PENDING`.
- The budget alert notifies and does not stop resources, and it covers the project
  resource group only (`docs/cost_report.md` section 3).
- Cost of serverless SQL queries and Power BI refreshes is not measured separately
  (`docs/cost_report.md` section 2).
- The dashboard figures are shown rounded, so they are compared after rounding the
  SQL output the same way (`powerbi/tests/test_sql_results.md` section 3).
- There is no scheduled run; the notebooks are run by hand or through the
  pipeline, which is triggered by hand. A failed pipeline run is alerted by an
  Azure Monitor metric alert that emails the project owner (`docs/monitoring.md`
  section 5 and sections 9 to 16).
- Notebooks 08, 09 and 10 are demonstrations run by hand and are not pipeline
  activities, so a successful pipeline run says nothing about them
  (`docs/monitoring.md` section 8).

## 8. Cost of execution

| Period | Cost | Source |
|---|---|---|
| November 2026, full month | 10.98 USD | `docs/cost_report.md` section 1 |
| December 2026 to 2026-12-05 | 3.72 USD (Synapse 3.70, storage 0.01) | same |
| Budget | 20 USD monthly, not exceeded | same |
| Largest single item | dedicated SQL pool, 2.00 USD for the 2026-12-04 load run at 1.51 USD per hour | same |

The portal forecast of 47.57 USD for December extends four days of setup work
across the month; the same portal forecasts 16.02 USD for the 30 days to
2026-12-05. Both are recorded in the cost report, which also explains why the
figure follows the window rather than a change in workload.

## 9. Automated checks

- GitHub Actions, one job `Repository checks` on every push: notebook JSON validity,
  Python compile, a guard against machine paths, the pytest suite, a secret scan,
  and the README links and assets. It is read-only and holds no Azure credentials
  (ADR 0007).
- `tests/` holds one README and three suites, 55 tests in total, all offline. Two of
  them assert that the numbers recorded across the documents still agree with each
  other; the third tests the ingestion validation script with a fake reader.
- Notebooks 00, 02 and 05 are gates as well: 00 stops with an error if any
  ingestion check fails, 02 stops when the counts do not reconcile, and 05 raises
  at the end when Gold does not reconcile with Silver.

## 10. What this report does not cover

- Ownership. Ownership is indexed in `docs/planning/team_responsibilities.md`,
  which maps each member to their deliverables and is the current record. The
  per-file statements it summarises remain in place: the `Owner` line at the top
  of `pipelines/pipeline_documentation.md`, the `Role` line at the top of
  `docs/dimensional_model_documentation.md`, the `Owner` row and the two `Owner`
  columns of `docs/data/silver_data_contract_en.md`, the `Owner` column of the
  decisions table in `docs/data/data_contract.md`, the `Owner` line in notebook
  00, the member named in the titles of notebooks 02 to 05, the two members named
  inside notebook 01, and the `Author` header of seven of the nine scripts in
  `sql/`. The upload row in section 9 of the pipeline documentation and the run
  log in `powerbi/tests/test_sql_results.md` are the two ownership statements
  tied to a specific run. The index does not yet cover every deliverable.
- A future plan or a schedule. No dated plan exists in the repository.
- The Power BI report contents, beyond the five recorded SQL checks.
- Anything that happened outside Azure and GitHub, because it would not be
  recorded here.
