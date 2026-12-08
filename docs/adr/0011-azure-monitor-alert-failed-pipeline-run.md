# ADR 0011: Azure Monitor alert on a failed pipeline run

Date: 2026-12-08
Status: Implemented

## Context

The pipeline `pl_retail_end_to_end` is triggered by hand and nothing runs on a schedule (ADR 0008). A failed run is therefore visible only to someone who opens the Monitor hub or starts the health check notebook, and both of those happen after the fact, if at all. The project's only notification so far is the budget alert, which has no action group (ADR 0006), so there was no channel for an operational message.

The subscription is Azure for Students with a 20 USD monthly budget, so an alert has to stay inside the free allowances of Azure Monitor or be small enough to measure.

Synapse publishes the outcome of pipeline runs as the platform metric `IntegrationPipelineRunsEnded` with a `Result` dimension, so a failure can be detected from the metric alone, without adding code to the pipeline and without a log workspace.

## Decision

- One Azure Monitor metric alert rule, `alert-retail-pipeline-failed`, in `rg-retail-data-platform`, region Global, severity 2 (Warning), enabled on creation and resolving alerts automatically.
- Signal `IntegrationPipelineRunsEnded` on the workspace `synapse-retail-mwd`, dimension `Result = Failed`, aggregation Total, operator Greater than, threshold 0, evaluated every minute over a 5 minute window. The `Pipeline` dimension is not filtered, so a failure in any pipeline of the workspace is caught.
- One action group, `ag-retail-alerts`, with a single email receiver: the project owner. The address is not recorded in this repository.
- Email only. No SMS, webhook, Logic App or automation runbook acts on the failure; the response is a person following the runbook in `docs/monitoring.md`, section 13.
- The rule is verified with a temporary failing pipeline, never with the production pipeline (`docs/monitoring.md`, section 12).

## Consequences

- A failed pipeline run is known within about a minute, and the email carries the rule name, the workspace and the time of the fire. The failed activity and its error code are in Monitor, Pipeline runs.
- The alert notifies and nothing more. A run that fails while nobody reads the mail stays failed. The alert is not a retry and not a repair.
- Delivery depends on a verified email receiver. Until the receiver is confirmed, the rule fires and no email is sent, with no error shown anywhere. That happened on 2026-12-08 and is now the first thing to check when a test produces no mail.
- The alert covers pipeline runs only. A notebook started by hand, a run that succeeds with bad data, the serverless SQL database and the Power BI refresh are outside it; data correctness stays with notebooks 03, 05 and 07.
- Cost: one metric time series and one email per fire, inside the 10 free metric time series and the 1,000 free emails per month that Azure Monitor includes, so the rule is expected to cost nothing at this size. No measured amount exists for it.
- The rule and the action group are two resources in the resource group, so the resource count recorded in `infrastructure/resource_inventory.md` on 2026-12-05 no longer describes the group. That file needs a dated update.
- Testing the alert leaves a failed run in Monitor's run history and needs a temporary pipeline that has to be deleted afterwards.

## Evidence

- `docs/monitoring.md`, sections 9 to 16: configuration, delivery, test method, runbook, cost, and the end-to-end run of 2026-12-08.
- The alert fired on 2026-12-08 at 12:34 UTC, and the notification email is dated 12:34:22 UTC.
- Metric definition: Microsoft Learn, Supported metrics for Microsoft.Synapse/workspaces, `IntegrationPipelineRunsEnded`, dimensions `Result`, `FailureType` and `Pipeline`, 1 minute granularity.
- Free units: https://azure.microsoft.com/en-us/pricing/details/monitor/
