# Pipeline Monitoring, Alerting and Health Check

Scope: how to see whether the latest batch is healthy, and how the project is told when a pipeline run fails. The health check is `notebooks/07_pipeline_health.ipynb`; it is read-only, it reads `05-audit/data_quality/` and writes nothing. The alert is one Azure Monitor metric alert that emails the project owner when a pipeline run ends Failed; it was created and verified end to end on 2026-12-08 (sections 9 to 16).

Batch: `batch_date = 2026-01-01`. Active entities: `orders`, `order_items`, `order_payments`, `customers`, `products`, `sellers`, `product_category_translation`. `geolocation` and `order_reviews` are out of scope and are not processed.

## 1. What is checked, and where the result lives

| Step | Notebook | What it checks | Audit path (under `05-audit/data_quality/`) |
|---|---|---|---|
| Ingestion | `00_validate_ingestion.ipynb` | All 9 files present and not empty, row counts, header names | `ingestion_validation/batch_date=<batch>` |
| Profiling | `01_data_profiling.ipynb` | Nulls, duplicates, cross-table orphans, per entity (information, no pass or fail) | `profiling/entity=<entity>/batch_date=<batch>` |
| Reconciliation | `02_bronze_to_silver.ipynb` | `input rows = valid rows + rejected rows`; stops the notebook if not equal | `reconciliation/entity=<entity>/batch_date=<batch>` |
| Data quality | `03_data_quality.ipynb` | Schema, nulls, unique keys, domain rules, foreign keys, rejection rate | `results/entity=<entity>/batch_date=<batch>` |
| Gold | `05_gold_reconciliation_tests.ipynb` | Key uniqueness, grain, foreign keys, reconciliation with Silver | Printed in the notebook (nothing is saved) |

Statuses used by the checks: PASS, WARN (reported, does not stop the run) and FAIL (breaks a contract rule and stops the run: notebooks 00 and 03 end with an assert on any FAIL).

Rejection threshold: at most 5 percent of input rows rejected per entity (`THRESHOLD_PCT = 5.0` in notebook 03). The Silver data contract records this threshold as kept at 5 percent (decision 4 in section 15).

## 2. Health check notebook

`07_pipeline_health.ipynb` reads the audit results of one batch and prints:

1. One row per entity: status, input, valid and rejected rows, whether the counts reconcile, and the number of PASS, WARN and FAIL checks.
2. Every WARN and FAIL check with its details.
3. The ingestion validation summary.
4. A verdict: `HEALTHY` or `ATTENTION NEEDED`.

Entity status:

| Status | Meaning |
|---|---|
| PASS | All checks PASS and `input = valid + rejected` |
| WARN | No FAIL, at least one WARN |
| FAIL | At least one FAIL check, or the counts do not reconcile |
| NOT RUN | No reconciliation or no quality results found for the batch |

Set `RAISE_ON_FAIL = True` in the configuration cell to make the notebook stop with an error when any entity is FAIL or NOT RUN, or when the ingestion validation has a FAIL.

## 3. Run order

1. `00_validate_ingestion` (all 9 files).
2. `01_data_profiling`, `02_bronze_to_silver`, `03_data_quality`, one entity per run, for each active entity.
3. `04_silver_to_gold`, then `05_gold_reconciliation_tests`.
4. `06_business_insights` for the read-only queries over Gold.
5. `07_pipeline_health` to see the state of the whole batch.

The Synapse pipeline `pl_retail_end_to_end` runs `11_ingest_from_source` first, then notebooks 00 and 02 to 07, in this order (section 8); notebook 01 stays manual, and notebooks 08, 09 and 10 are demonstrations run by hand, so nothing on this page covers their runs or their output.

## 4. What to do when a status is not PASS

| Status | Action |
|---|---|
| NOT RUN | Run notebooks 02 and 03 for that entity and batch, then run the health check again. |
| FAIL from ingestion validation | Check the upload in `01-raw` (missing file, wrong file, changed header) before running any other notebook. |
| FAIL because counts do not reconcile | Re-run notebook 02 for the entity. Writes only replace the `batch_date` partition, so a re-run does not duplicate data. |
| FAIL from a quality check | Read the check name and details in section 2 of the health check, fix the cause in Bronze or in the rules, re-run notebooks 02 and 03 for the entity. |
| WARN | Read the details. A WARN does not stop the pipeline; document the decision if the rows are kept. |

Known WARN in the latest full run: 9 rows in `order_payments` have `payment_value = 0`. The contract allows zero as a non-negative value, so the rows stay in Silver (`docs/run_results/README.md`).

## 5. Limits

- The health check shows the state saved by the last run of each notebook. It does not re-run any check and does not look at the data itself.
- Notebook 05 saves nothing, so Gold results are not part of the health check. The Gold run result is in `docs/dimensional_model_documentation.md` (section 7).
- There is no scheduled run. The notebooks can be run by hand, or through the Synapse pipeline `pl_retail_end_to_end` (section 8), which is triggered by hand.
- Correction 2026-12-08: this page used to say that there is no alert on a failure. That is no longer true. An Azure Monitor metric alert, `alert-retail-pipeline-failed`, emails the project owner when a pipeline run ends with Result = Failed (sections 9 to 16). It reads the platform metric, not the audit zone, so it also catches a run that fails before the health check notebook starts.

## 6. Cost

One short Spark session on the existing `sparkretail` pool (Small, auto-pause after 5 idle minutes): about fifteen small Parquet reads and no write. The cost comes from the session time. Stop the session after the run. The cost of this notebook alone was not measured separately, because other Spark sessions ran in the same period; `docs/cost_report.md` shows how to read the total.


## 7. Latest health check

Run of `notebooks/07_pipeline_health.ipynb` on Synapse on 2026-11-30 for batch `2026-01-01`. All cells ran without errors. The audit results it read were last saved on 2026-11-29 (last checked column).

| Entity | Status | Input rows | Valid rows | Rejected rows | Reconciles | WARN checks |
|---|---|---:|---:|---:|---|---:|
| orders | PASS | 99,441 | 99,441 | 0 | true | 0 |
| order_items | PASS | 112,650 | 112,650 | 0 | true | 0 |
| order_payments | WARN | 103,886 | 103,886 | 0 | true | 1 |
| customers | PASS | 99,441 | 99,441 | 0 | true | 0 |
| products | PASS | 32,951 | 32,951 | 0 | true | 0 |
| sellers | PASS | 3,095 | 3,095 | 0 | true | 0 |
| product_category_translation | PASS | 71 | 71 | 0 | true | 0 |
| Total | | 451,535 | 451,535 | 0 | | 1 |

The counts match the run results in `docs/run_results/README.md`. The WARN on `order_payments` is consistent with the known warning there: 9 rows have `payment_value = 0`, which the contract allows (see section 4 of this page).

## 8. Synapse pipeline

The notebooks can also be run as one pipeline: `pl_retail_end_to_end` in the Synapse workspace runs `11_ingest_from_source` first, then notebooks 00 and 02 to 07, in order with On-success links. It is started by hand (Trigger now); there is no schedule. A failed activity stops the chain and marks the run Failed. Runs are watched in the Monitor hub under Pipeline runs.

Notebook 01 stays out of the pipeline on purpose: its second part is local pandas code that is marked "Not for running on Synapse", and a pipeline runs the whole notebook. Its profiling output for this batch already exists in `05-audit` from the manual full run, so the health check is unaffected.

First run: 2026-12-04, all 7 activities Succeeded, about 14.5 minutes end to end. First run with the ingest activity: 2026-12-09, all 8 activities Succeeded, 16m29s (run `0304779c`). Full details and settings: `pipelines/pipeline_documentation.md`, section 12.

## 9. What is monitored, and why

The alert watches one thing: a Synapse pipeline run that ends with Result = Failed in the workspace `synapse-retail-mwd`.

It is needed because the pipeline is triggered by hand and nothing runs on a schedule (section 8), so a failed run is visible only to someone who opens the Monitor hub or starts the health check (section 2). The health check has to be started by hand as well, and it reports on a batch that has already been written; it says nothing about a run that failed before it reached it.

What the alert does not cover:

- Notebooks started by hand outside the pipeline. Notebook 01 stays manual (section 8).
- A run that succeeds but writes data that breaks a contract rule. That is the quality checks' job (section 1) and the health check's verdict (section 2).
- The serverless SQL database, the Power BI refresh, storage and cost.
- Any response. The alert sends an email; it does not retry, repair or stop anything (section 11).

Timing: the rule is evaluated every minute over a 5 minute window, so a failed run is noticed within about a minute of the run ending. On 2026-12-08 the alert fired at 12:34 UTC and the email is dated 12:34:22 UTC (section 16).

## 10. Alert rule configuration

| Setting | Value |
|---|---|
| Name | `alert-retail-pipeline-failed` |
| Type | Metric alert rule, Azure Monitor |
| Resource group | `rg-retail-data-platform` |
| Region | Global |
| Severity | 2 - Warning |
| Enabled | On creation |
| Automatically resolve alerts | On |
| Scope | The Synapse workspace `synapse-retail-mwd`. The rule itself is a resource in `rg-retail-data-platform`. |
| Signal | `IntegrationPipelineRunsEnded`, shown in the portal as "Pipeline runs ended" |
| Dimension filter | `Result` = `Failed`; the other values are excluded |
| Aggregation | Total (Sum) |
| Operator | Greater than |
| Threshold | 0 |
| Evaluation frequency | 1 minute |
| Aggregation granularity, the lookback | 5 minutes |
| Action group | `ag-retail-alerts` (section 11) |

The signal is a platform metric of the Synapse workspace: "Pipeline runs ended, count of integration pipeline runs that succeeded, failed, or were cancelled", with the dimensions `Result`, `FailureType` and `Pipeline`, at a 1 minute granularity (Microsoft Learn, Supported metrics for Microsoft.Synapse/workspaces).

Total greater than 0 over a 5 minute window is satisfied by any failed run in that window. The `Pipeline` dimension is left unfiltered, so a failure in any pipeline of the workspace is caught, including the temporary test pipeline in section 12.

## 11. How the notification is delivered

The rule has one action: send an email through the action group `ag-retail-alerts` in `rg-retail-data-platform`. The group has a single email receiver, the project owner. The address is deliberately not recorded in this repository.

The receiver has to be verified before Azure delivers anything. A new receiver gets a message with the subject "Action required: Verify your email for Azure Monitor action group", and until the link in it is confirmed, the rule fires and no email is sent, with no error shown anywhere. After confirmation Azure sends "You're now in the ... action group". This is not a formality: on 2026-12-08 the first failed run fired no alert and produced no email for exactly this reason (section 16).

The message that arrives, from `azure-noreply@microsoft.com`, is headed "Azure: Activated Severity: 2 alert-retail-pipeline-failed". Its body names the rule, the workspace and the UTC time of the fire.

Nothing else is attached to the group: no SMS, no webhook, no Logic App, no automation runbook. The alert informs a person; it does not act on the failure.

Free units: 1,000 notification emails per month (section 15).

## 12. How to verify the alert still works

Do not test with the production pipeline. A failed run of `pl_retail_end_to_end` would leave a batch half written and would put a failure in the project record for no reason. The method used on 2026-12-08, and the one to repeat:

1. In Synapse Studio, open Integration and create a pipeline named `pl-alert-test-fail` with one Fail activity. Set its error code to `TestFailure` and add a short message.
2. Publish all, then Trigger now, and confirm in Monitor, Pipeline runs that the run ended Failed with the error code `TestFailure`.
3. Wait about two minutes, then look at Monitor, Alerts, and at the inbox of the action group receiver.
4. Delete the temporary pipeline and publish again, so the workspace holds no unused artifact.
5. If nothing arrives, check the receiver status first (section 11). An unverified receiver is the most likely cause, and it is silent.

A Fail activity runs no compute. The test costs the pipeline run itself, an orchestration activity run like any other (the per-activity charge noted in `pipelines/pipeline_documentation.md`, section 12); the amount was not measured separately. The failed test run stays in Monitor's run history after the temporary pipeline is deleted.

## 13. What to do when the alert email arrives

1. Read the rule name and the UTC time in the email. That is the time the alert fired, not the time the run started.
2. Open the workspace in Synapse Studio, Monitor, Pipeline runs, and find the failed run in the last few minutes.
3. Open the failed activity and read the error code and the message. That decides which of the next steps applies.
4. If the failure is a contract rule or a count that does not reconcile, read what the notebook wrote under `05-audit` for that entity and batch, fix the cause, and re-run the entity. A re-run replaces only its `batch_date` partition, so it does not duplicate data.
5. If the failure is the Spark pool, a credential or a missing file in `01-raw`, fix that first; the notebooks cannot do anything about it.
6. After the fix, run `07_pipeline_health` (section 2) and confirm the batch reads `HEALTHY`.
7. No manual close is needed: the rule resolves the alert automatically once the window holds no failed run.
8. If a run fails and no email arrives, treat it as a delivery fault, not as a healthy pipeline. Check the receiver status and Monitor, Alerts.

The alert does not replace the health check. The alert says that a run failed; the health check says what state the batch is in.

## 14. Where the rule lives in Azure

| What | Where |
|---|---|
| The rule | Azure portal, Monitor, Alerts, Alert rules, filtered to `rg-retail-data-platform`. It is a resource in that group, named `alert-retail-pipeline-failed`, region Global |
| The action group | Monitor, Alerts, Action groups, `ag-retail-alerts`; its Notifications tab lists the one email receiver |
| Fired and resolved alerts | Monitor, Alerts, the Alerts page, filtered by severity or by rule name |
| The metric behind it | The workspace `synapse-retail-mwd`, Metrics, `IntegrationPipelineRunsEnded` split by `Result` |

Not recorded in this repository, on purpose: the subscription ID, the tenant ID, the resource ID and the receiver's email address (`infrastructure/configuration_template.md`, section 12).

## 15. Cost of the alert

The rule monitors one metric time series on one workspace, and the action group sends one email per fire. Azure Monitor includes 10 monitored metric time series per month and 1,000 notification emails per month at no charge, so this rule is expected to cost nothing at this size. The creation page in the portal showed an estimate of 0.10 USD per month; that is the list price before the free monthly allowance, and the billing basis above is what decides the actual charge. Above the free units, a metric alert is billed per metric time series per month, not per rule (Azure Monitor pricing, https://azure.microsoft.com/en-us/pricing/details/monitor/).

Cost analysis in the portal has not been read for this rule, so this section records the billing basis and not a measured amount. Measured project spend is in `docs/cost_report.md`.

## 16. End-to-end verification, 2026-12-08

| Time (UTC) | Time (EET) | What happened |
|---|---|---|
| 12:01 | 14:01 | `pl-alert-test-fail` triggered by hand; the run failed with `TestFailure`, as designed. No alert and no email: the action group receiver was still unverified. |
| 12:29:19 | 14:29:19 | The verification message for the receiver arrived. |
| 12:29:45 | 14:29:45 | Confirmation that the receiver is now in the action group. |
| about 12:32 | about 14:32 | `pl-alert-test-fail` triggered a second time, after verification. |
| 12:34 | 14:34 | Alert fired: 1 Warning on `synapse-retail-mwd`, rule `alert-retail-pipeline-failed`. |
| 12:34:22 | 14:34:22 | Notification email received, subject "Azure: Activated Severity: 2 alert-retail-pipeline-failed". |
| after 12:34 | after 14:34 | Temporary pipeline deleted and the workspace published again (section 12, step 4). |

Result: the chain is proven end to end. A run fails, the metric records it, the rule fires, the action group delivers the email. The evidence is the alert in Monitor, Alerts and the email of 12:34:22 UTC.

Not tested: two failed runs inside the same 5 minute window, whether that produces one alert or two, and the automatic resolution after a clean run.
