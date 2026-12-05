# Data Quality Report

Scope: the seven active entities of batch `2026-01-01`, on the Synapse Spark pool
`sparkretail`. Every figure in this report is copied from a result already
recorded in this repository. Nothing is recomputed here, and each section names
the file it came from.

## 1. What was checked

Notebook `notebooks/03_data_quality.ipynb` checks each Silver entity for schema,
nulls, unique key, foreign key, and the share of rejected rows against a
threshold. The rules come from the Silver data contract, closed 2026-12-03.

Source: `docs/run_results/README.md`, section 03; `docs/data/silver_data_contract_en.md`.

## 2. Result by entity

| Entity | Input rows | Valid rows (Silver) | Rejected rows (Quarantine) | Verdict |
|--------|-----------:|--------------------:|---------------------------:|---------|
| orders | 99,441 | 99,441 | 0 | PASS |
| order_items | 112,650 | 112,650 | 0 | PASS |
| order_payments | 103,886 | 103,886 | 0 | PASS with 1 WARN |
| customers | 99,441 | 99,441 | 0 | PASS |
| products | 32,951 | 32,951 | 0 | PASS |
| sellers | 3,095 | 3,095 | 0 | PASS |
| product_category_translation | 71 | 71 | 0 | PASS |
| **Total** | **451,535** | **451,535** | **0** | **All PASS, 1 WARN** |

Source: `docs/run_results/README.md`, the "02 and 03 - All Active Entities
(summary)" table for batch `2026-01-01`.

## 3. Rejected rows

Zero for all seven entities, so the quarantine layer is empty for this batch.

Source: the same table, and the `02_orders_rejections.png` screenshot in
`docs/run_results/`, which shows the empty rejection-reason distribution for
`orders`.

## 4. The one warning

`order_payments`: 9 rows have `payment_value = 0`. This is a WARN and not a FAIL,
because the contract allows zero as a non-negative value. The rows are kept in
Silver and reported for review.

Source: `docs/run_results/README.md`, section "Warning".

## 5. Entities out of scope

`geolocation` (1,000,163 rows) and `order_reviews` (99,224 rows) passed ingestion
validation and are not processed into Silver. They are out of scope for this
batch and gated behind `ALLOW_PENDING`.

Source: `docs/run_results/README.md`, section "Pending entities";
`notebooks/02_bronze_to_silver.ipynb`.

## 6. Upstream: ingestion validation

Before any quality check, notebook 00 validated the nine source files: 37 checks
passed, 0 warnings, 0 failures, all 9 files present, and row counts equal to the
contract.

Source: `docs/run_results/README.md`, section 00; `pipelines/pipeline_documentation.md`,
sections 6 and 8.

## 7. Profiling, for context

`orders` was profiled at 99,441 rows and 8 columns, with 0 referential integrity
violations and 775 orders without items, which matches the data contract. The
column-level profile of the nine source files is `docs/data/data_profiling_report.md`.

Source: `docs/run_results/README.md`, section 01.

## 8. Where the evidence is

- Screenshots: `docs/run_results/03_orders_quality_report.png`,
  `03_orders_session.png`, `02_orders_reconciliation.png`, `02_orders_rejections.png`.
- Ingestion log: `pipelines/ingestion/ingestion_log_20261129T130437Z.json`. Its
  expected and actual counts match the input column of section 2.
- Audit output written by the notebooks: `05-audit/data_quality/`, path pattern in
  `pipelines/pipeline_documentation.md`, section 6.

## 9. What this report does not cover

- Gold reconciliation and the star schema. That is notebook 05, reported in
  `docs/run_results/README.md`, section 05.
- File contents or checksums. Validation compares counts, presence, size and
  headers, not bytes (`pipelines/pipeline_documentation.md`, section 10).
- The two pending entities.
- Column statistics. That is the profiling report, not a quality gate.

## 10. How to refresh it

After a new batch, run notebook 02 and then 03, or the pipeline
`pl_retail_end_to_end`, and copy the new summary table and verdicts into sections
2 to 4 with the run date.
