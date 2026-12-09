# Release notes

One section per release. The GitHub release body carries the summary; this file carries the full record and is updated in the release commit.

| Release | Date | Tag | Summary |
|---|---|---|---|
| v1.3 | 2026-12-09 | `v1.3` | Automated ingestion from Kaggle as the first pipeline activity, and the exploratory split of notebook 01 |
| v1.2 | 2026-12-06 | `v1.2` | Review corrections, the infrastructure record and the planning documents |
| v1.1 | 2026-12-04 | `v1.1` | Orchestration pipeline and portability fixes |
| v1.0 | 2026-12-03 | `v1.0` | First release: Bronze, Silver, Gold and Power BI |

## v1.3 - Automated ingestion from the source, and the exploratory split (2026-12-09)

This section is the body of the GitHub release `v1.3`, tagged on `main` after this file is committed. The pipeline now starts from the Kaggle source instead of a manual upload, and the exploratory half of notebook 01 is kept in its own file. The measured values recorded in v1.2 are unchanged: every check that asserts them passed in the run of 2026-12-09.

### What changed on 2026-12-08

Ingestion notebook
- `notebooks/11_ingest_from_source.ipynb` added: it downloads the 9 Olist CSV files from Kaggle with `kagglehub`, copies them unchanged to `01-raw/<group>/`, and records row count, size and SHA-256 per file in `05-audit/ingestion/`. The decision, its parameters and the audit table are in ADR 0008, amendment 2026-12-08.

Notebook 01 split
- The original exploratory profiling, which is local pandas code, is kept unchanged as `notebooks/exploratory/01b_original_exploratory_profiling.ipynb`. `notebooks/01_data_profiling.ipynb` now holds only the profiling that runs on Synapse, and `notebooks/README.md` describes both files.
- The reason: a pipeline runs a whole notebook, and the exploratory part cannot run there. While the two halves shared one file, notebook 01 could not be part of the pipeline.

### What changed on 2026-12-09

Pipeline
- The ingest notebook is the first activity of `pl_retail_end_to_end`, before `00_validate_ingestion`. The pipeline now runs 8 activities and starts from the source; the manual upload is no longer part of the procedure.
- The first attempt, run `70707f3c`, failed in that activity after 3m49s: `errorCode 6002`, `MagicUsageError: %pip magic command is disabled`, `failureType UserError`.
- Cause: `%pip` and `%conda` are disabled inside a pipeline run by design. Microsoft's package documentation states this, and recommends installing the library on the Spark pool for pipeline runs.
- Fix: `kagglehub` is installed on `sparkretail` from a `requirements.txt` uploaded in Synapse Studio under Manage > Apache Spark pools > sparkretail > Packages. Saving starts the system job `SystemReservedJob-LibraryManagement`; when it completes, the pool restarts and new sessions have the library. The notebook cell that installed the package now only imports it. ADR 0008, amendment 2026-12-09.
- The notebook header was corrected from "# 09 - Ingest from source (Member 2)" to "# 11 - Ingest from source", to match its file name and its place in the run order.

Documentation
- `pipelines/pipeline_documentation.md`: sections 5, 8, 11 and 12 record the ingest step, the pool package and the run history.
- ADR 0008: the placeholders of the 2026-12-08 amendment filled, and the 2026-12-09 amendment added.
- `docs/run_results/README.md`: a section for notebook 11 and a section for the 8-activity run, with the start time and duration of each activity.
- `docs/run_results/pipeline_run_ingest.png`: Monitor view of run `0304779c`.

### Verified results

- Run `0304779c-5e77-41a7-9fad-390c36178ad0`, 2026-12-09, triggered by hand: all 8 activities Succeeded, 16m29s from the start of the first activity to the end of the last.
- Per activity: 11 ingest from source 4m18s, 00 validate ingestion 1m48s, 02 bronze to silver 1m18s, 03 data quality 1m48s, 04 silver to gold 2m19s, 05 gold reconciliation 1m48s, 06 business insights 1m33s, 07 pipeline health 1m33s.
- The 9 files were copied to `01-raw` and notebook 00 validated them in the same run. The later activities that assert the counts and totals above all passed, so the Silver, Gold and Power BI values recorded in v1.2 still hold.
- The repository now holds 12 notebooks (00 to 11) plus the one file under `notebooks/exploratory/`, 13 architecture decision records, 9 SQL scripts, and three pytest suites with 55 tests.

### Limits

- The ingest notebook no longer installs its own dependency. A pool that runs it needs `kagglehub` in its packages, otherwise the first activity fails at the import.
- The exported pipeline definition in `pipelines/pl_retail_end_to_end.json` predates the ingest activity and still shows 7 activities. Section 12 of `pipelines/pipeline_documentation.md` is the current activity list; the export is the record of the 2026-12-05 publish.

## v1.2 - Review corrections and the infrastructure record (2026-12-06)

This section is the body of the GitHub release `v1.2`, tagged on `main` after this file is committed. The data platform itself is unchanged from v1.1: no notebook, script, query or report was rebuilt and no measured number moved.

### What changed since v1.1

Planning documents
- `docs/planning/roadmap.md`: the phases from Day 1 to Day 7 with their status, the design changes against the original plan, and Phase 10 recorded as Done. The planned duration is one week.
- `docs/planning/team_responsibilities.md`: what each member owns and delivers, and the handoffs between them.
- `docs/planning/working_agreements.md`: the rules the team works by.

Infrastructure record
- `infrastructure/resource_inventory.md`: every Azure resource that exists, with its name and recorded state, linked from `infrastructure/README.md`.
- `infrastructure/configuration_template.md`: the values to fill when the environment is rebuilt, linked from `infrastructure/README.md`.

Notebooks
- Every notebook header states how to run it, its inputs and its outputs (notebooks 00 to 08).
- `notebooks/README.md` added: the run order, what each notebook does, and the parameters.
- The stale duplicate of the Gold build notebook was removed.

Corrections from a third review pass over every document
- Budget creation date corrected to 2026-11-01 in `docs/security.md`, `docs/cost_report.md` and `reports/execution_report.md`, with a dated amendment in ADR 0006.
- ADR 0010: dated amendment withdrawing the December headroom figure of about 9 USD. The budget resets each month, so November spend does not reduce the December headroom.
- `docs/cost_report.md`: the pool hours figure and the cost-analysis caption.
- `pipelines/pipeline_documentation.md`: the Spark pool memory.
- `docs/monitoring.md`: the cost sentence.
- `reports/execution_report.md`: the ownership statement.
- `powerbi/tests/test_sql_results.md`: the five SQL checks are numbered.
- `docs/run_results/README.md`: the scope line, and the pipeline run scope.
- `docs/insights.md`: the rounding in the share column, and the missing November 2016 line.
- `powerbi/README.md`: the partial tree replaced with the files the report uses.
- `docs/planning/roadmap.md` and the ownership index: statuses corrected, and the deliverables that had no row added.

Screenshots
- The budget screenshot was replaced with one that carries no personal name.
- Managed identity object ID, tenant ID and admin username blanked in the workspace and IAM screenshots.
- The Synapse account bar cropped from the run-results screenshots.
- `docs/screenshots/README.md` lists every identifier removed from every screenshot.

### Verified results

Unchanged by this release. Each value is from the document the README cites for it.
- Silver, run of 2026-11-29: 451,535 rows across 7 entities, 0 rejected, all checks PASS with 1 WARN (9 zero-value payments in `order_payments`).
- Gold, 2026-11-30: `fact_sales` 112,108 rows, revenue 13,496,408.43, freight 2,241,259.09, 0 rows on an Unknown dimension key.
- Power BI, 2026-12-03: 5 of 5 SQL checks match. 98,205 distinct orders, average order value 137.43.
- Pipeline, 2026-12-04: `pl_retail_end_to_end`, 7 of 7 activities Succeeded.
- Azure spend, 2026-12-05: 3.72 USD for December to date at resource group scope, against a 20 USD monthly budget.

### Scope notes
- `geolocation` and `order_reviews` are out of scope and are not processed.
- Incremental loading is a design only and is not implemented.
- The Olist CSV files are not in this repository; `data/sample/` holds the first 100 rows of each.

## v1.1 - Orchestration pipeline and portability fixes (2026-12-04)

Second release. The data platform is unchanged from v1.0.

- Orchestration: the Synapse pipeline `pl_retail_end_to_end` ran notebooks 00 and 02 to 07 in order at this release. First run 2026-12-04: 7 of 7 activities Succeeded. Manual trigger, no schedule. The pipeline has since gained the ingest notebook as its first activity; see v1.3.
- Portability: machine-specific paths removed from the ingestion script and from notebook 01 Part 2, and `requirements.txt` added for the ingestion validator.
- CI: a check compiles the ingestion script and rejects machine-specific paths.
- Docs: architecture diagram redrawn, monitoring and pipeline documentation updated, cost report updated, the pipeline Monitor screenshot added to the run evidence, and dead report links fixed in notebooks 00 and 03.

## v1.0 - First release (2026-12-03)

Bronze, Silver, Gold, serverless SQL and the Power BI report. The counts below are those at the tag.

- ADLS Gen2 lake with zones for raw (Bronze), processed (Silver, Parquet), curated (Gold star schema), quarantine and audit.
- 8 Synapse notebooks (00 to 07).
- Data contracts, data dictionary, lineage, security overview, cost report and 7 architecture decision records.
- 8 serverless SQL scripts and a Power BI report with its SQL reconciliation checks.
- GitHub Actions checks: notebook JSON, secret scan, README links.

Counts in the repository on 2026-12-08, for reference: 11 notebooks (00 to 10), 13 architecture decision records, 9 SQL scripts, and three pytest suites with 55 tests.

Updated 2026-12-08: three records and two notebooks were added after v1.2. ADR 0011, Azure
Monitor metric alert on a failed pipeline run, documents `docs/monitoring.md` sections 9 to
16. ADR 0012, slowly changing dimensions type 2 on an isolated path, documents
`docs/dimensional_model_documentation.md` section 8 and `notebooks/09_scd_type2_dimensions.ipynb`,
which ran on 2026-12-08: version 1 reproduced the production dimension counts (32,952 product,
96,097 customer, 3,096 store), the merge created 8 versions, and the fact total stayed at
13,496,408.43. ADR 0013, streaming ingestion from a file source, documents `docs/streaming.md`
and `notebooks/10_streaming_ingestion.ipynb`, which ran on 2026-12-08: 2,000 order items arrived
as two files of 1,000, the checkpoint carried the batch sequence across a restart (batch 0 with
1,000 rows, batch 1 with 1,000 rows, batch 2 with 0), and 2,000 rows were written with 0
duplicated business keys. The repository therefore holds 13 architecture decision records and 11
notebooks (00 to 10). The other counts on the line above are unchanged. The count as of 2026-12-09 is in v1.3.
