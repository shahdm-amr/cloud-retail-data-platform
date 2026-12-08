# Release notes

One section per release. The GitHub release body carries the summary; this file carries the full record and is updated in the release commit.

| Release | Date | Tag | Summary |
|---|---|---|---|
| v1.2 | 2026-12-06 | `v1.2` | Review corrections, the infrastructure record and the planning documents |
| v1.1 | 2026-12-04 | `v1.1` | Orchestration pipeline and portability fixes |
| v1.0 | 2026-12-03 | `v1.0` | First release: Bronze, Silver, Gold and Power BI |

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

- Orchestration: the Synapse pipeline `pl_retail_end_to_end` runs notebooks 00 and 02 to 07 in order. First run 2026-12-04: 7 of 7 activities Succeeded. Manual trigger, no schedule.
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

Counts in the repository now, for reference: 11 notebooks (00 to 10), 13 architecture decision records, 9 SQL scripts, and three pytest suites with 55 tests.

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
notebooks (00 to 10). The other counts on the line above are unchanged.
