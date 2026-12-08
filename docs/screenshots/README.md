# Environment screenshots

Each image below shows one part of the Azure environment this project runs on, and which requirement it evidences.

| File | What it shows | What it evidences |
|---|---|---|
| 01-resource-group-overview.jpg | The resource group rg-retail-data-platform with the storage account, Synapse workspace, Spark pool and dedicated SQL pool, all in Poland Central. The group holds six resources since 2026-12-08, two more than this image shows; see the first note under Notes | The whole environment exists in one resource group in one region |
| 02-resource-visualizer.jpg | The Synapse workspace with the storage account, Spark pool and SQL pool attached beneath it | The components are wired to the workspace, not merely co-located |
| 03-storage-account.jpg | Storage account stretaildatalake01: hierarchical namespace Enabled, StorageV2, locally redundant, TLS 1.2 | ADLS Gen2 is enabled, which the Bronze/Silver/Gold layout depends on |
| 04-containers.jpg | The retail-data container with 01-raw through 05-audit, plus 06-tmp and synapse | The medallion folder layout is in place |
| 05-spark-pool.jpg | Spark pool sparkretail: Small (4 vCores / 32 GB), automatic pausing enabled, 5 minutes idle | The pool is sized for cost control and stops when idle |
| 06-synapse-workspace.jpg | Synapse workspace overview with its managed identity and the ADLS Gen2 endpoint | The workspace has a managed identity and is bound to the data lake |
| 07-budget.jpg | Budget retail-budget: 20 USD per month, alerts at 50, 80 and 100 percent | A cost guardrail exists and warns before the budget is exhausted |
| 08-cost-analysis.jpg | Cost analysis, time range Last 30 days, chart axis December 1 to 31: 3.87 USD incurred, forecast 47.73 USD. The cost report records 3.72 and 47.57 at 17:07 on 2026-12-05; the two are readings of the same period at different times | Current spend against the budget above. The forecast projects the first four days of one-off setup across the whole month; see docs/cost_report.md |
| 09-iam-role-assignments.jpg | synapse-retail-mwd as a managed identity holding Storage Blob Data Contributor at the storage account scope | The workspace reads and writes the lake without keys or secrets |

## Notes

- Screenshot 08 shows an Alerts panel reading "No alerts set up". That panel is Azure Monitor resource and service-health alerting, not cost budgets. The budget alerts are in 07. Correction 2026-12-08: an Azure Monitor metric alert, `alert-retail-pipeline-failed`, now exists (`docs/monitoring.md` sections 9 to 16, ADR 0011). Screenshot 08 was taken on 2026-12-05, before that rule, and the image is left as it was taken. The same applies to 01: the action group `ag-retail-alerts` and the alert rule were added on 2026-12-08, after that image.
- Screenshot 04 shows "Authentication method: Access key" in the portal toolbar. That is how the container was browsed in the portal. The notebooks reach the lake through the workspace managed identity shown in 09.
- Identifiers were blanked in these images before they were committed: the subscription identifiers, the billing account identifier and the Entra admin address, the managed identity object ID and the SQL admin username in 06, and the truncated principal ID under the workspace name in 09. This list records what was removed as of 2026-12-06; it does not claim that the images contain nothing else that could identify an account.
