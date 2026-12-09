# Cost Report

## Summary

- **Latest reading (2026-12-09, about 11:12 Cairo time):** 10.86 USD for December 2026 to date, resource group `rg-retail-data-platform`, accumulated actual cost. Synapse 10.79, storage 0.07, Azure Monitor 0.00, bandwidth 0.00. Portal forecast for the month 44.40.
- **November 2026:** 10.98 USD for the full month, same scope. Synapse 10.95, storage 0.03, bandwidth 0.00.
- **Budget:** the limit is 20 USD (`retail-budget`) and has not been exceeded. December to date is 10.86, which is 54 percent of it.
- **What drives the cost:** almost all of the spend is Synapse compute, billed for the time a pool is running: the Spark pool `sparkretail` (Small) over the whole project, and the dedicated SQL pool `sqlpoolretail` (DW100c) for its one load run. Storage costs cents: 0.07 for December to date.
- **Main controls:** the Spark pool pauses after 5 idle minutes, the dedicated SQL pool is paused except during a load run, and the budget alert only sends a notification; it does not stop resources.

Scope: Azure cost of the Cloud Retail Data Platform (resource group `rg-retail-data-platform`, Poland Central) on an Azure for Students subscription, and the controls that keep it low. Figures are read from Azure Cost Management > Cost analysis on the dates shown. They are snapshots, not live values, and the forecast on a reading is a projection rather than an invoice.

## 1. Spend So Far

| Snapshot | Total (USD) | Detail |
|---|---|---|
| 2026-11-30, morning | about 7.19 | Synapse about 7.16, storage a few cents. Forecast 7.20, close to the total. |
| 2026-11-30, about 17:36 (Cairo time) | 7.49 | Subscription view, month Nov 2026. Synapse 7.46, storage 0.03, bandwidth 0.00. Resource group `rg-retail-data-platform` 7.21, location Poland Central 7.48. |
| 2026-12-01 (latest) | 10.98 | Resource group `rg-retail-data-platform`, month Nov 2026, actual cost. Synapse 10.95, storage 0.03, bandwidth 0.00. Location Poland Central 10.98. Cross-check, subscription view the same day: 11.26 (Synapse 11.22, storage 0.04). |
| 2026-12-05, about 17:07 (Cairo time) | 3.72 | Resource group `rg-retail-data-platform`, month Dec 2026, month to date, actual cost. Synapse 3.70, storage 0.01, bandwidth 0.00. Portal forecast for the month 47.57. |
| 2026-12-09, about 11:12 (Cairo time) | 10.86 | Resource group `rg-retail-data-platform`, month Dec 2026, accumulated, actual cost. Synapse 10.79, storage 0.07, Azure Monitor 0.00, bandwidth 0.00. Location Poland Central 10.86, Global 0.00. By resource: the three `synapse-retail-mwd` items 5.87, 4.79 and 0.11, `stretaildatalake01` 0.07, and the remaining items 0.03, 0.00 and 0.00. Each figure is rounded to the cent, so the resource items add to 10.87 against the 10.86 total. Portal forecast for the month 44.40. |

Notes:

- **Gold production run:** the morning snapshot is from before the Gold production run (notebooks 04 and 05 writing to `03-curated`) and does not include it. The Gold run uses the same Small pool. The execution timestamps in the notebook 04 output start at about 14:01 UTC (16:01 Cairo time) on 2026-11-30. Whether the 17:36 snapshot already includes the Gold run is not confirmed, because Cost analysis lags by several hours.
- **Subscription against resource group:** the 7.49 total is for the whole subscription, so it is higher than the 7.21 shown for the project resource group. The difference is small amounts in other resource groups.
- **The 2026-12-01 reading:** it is at resource group scope, so it compares directly with the 7.21 resource group figure of 2026-11-30. It rose by 3.77 (7.21 to 10.98). The subscription view the same day (11.26) is 0.28 higher than the resource group, the same gap as on 2026-11-30 (7.49 against 7.21).
- **What the rise covers:** every Spark session between the two readings and the delay of Cost analysis, so it cannot be assigned to one notebook. The reading was taken about a day after the Gold production run, longer than the usual delay, so it should include that run, but the figures do not show it separately.
- **The 2026-12-05 reading:** it is month to date, not a month total, so it is not comparable with the November rows. It covers the work of 2026-12-04, and the cost chart is flat since then. The 3.70 of Synapse splits as 1.68 for the Spark pool `sparkretail` and 2.00 for the dedicated SQL pool `sqlpoolretail`, which was resumed for the 2026-12-04 load run and shows Paused now. The workspace resource itself shows 0.02, consistent with the per-activity-run charge for the pipeline, and storage 0.01. Nothing is accruing.
- **The forecast on the 2026-12-05 reading:** 47.57 USD for the month against 3.72 actual. It extends the first four days of one-off setup work across the whole month. The same portal forecasts 16.02 USD for the 30 days to 2026-12-05, so the figure follows the window rather than a change in the workload. The budget alerts are on actual cost, and December is 19 percent of the 20 USD budget at that reading.
- **The 2026-12-09 reading:** it is accumulated month to date, taken about ten hours after the 8-activity pipeline run of 2026-12-09 (16m29s on `sparkretail`). It covers every Spark session since 2026-12-05: the work of building the ingest step, the failed attempt `70707f3c`, the successful run `0304779c`, and the sessions around them. The rise from 3.72 to 10.86 is 7.14, and almost all of it is Synapse compute, which is billed for the time a pool is running. Storage over the same period rose by 0.06, and Azure Monitor and bandwidth are 0.00.
- **The forecast on the 2026-12-09 reading:** 44.40 USD for the month against 10.86 actual. It projects the recent rate forward, and the recent rate includes the one-off work of building and running the ingest step, so it is a projection and not an invoice. The forecast moved from 47.57 on 2026-12-05 to 44.40 on 2026-12-09 while the actual spend rose from 3.72 to 10.86, which shows that the number follows the last few days rather than the whole month. December to date is 54 percent of the 20 USD budget, so the 50 percent alert threshold (10 USD) has been crossed and the 80 percent threshold (16 USD) has not.

## 2. What Costs Money

| Resource | Billing driver | Observed |
|---|---|---|
| Synapse Spark pool `sparkretail` (Small) | Time the pool is running, per vCore-hour | Almost all of the spend; 10.79 of the 10.86 on the 2026-12-09 reading is Synapse |
| Dedicated SQL pool `sqlpoolretail` (DW100c) | Time the pool is resumed, 1.51 USD per hour at list price | 2.00 USD for the 2026-12-04 load run (ADR 0010); paused now |
| ADLS Gen2 storage `stretaildatalake01` | GB stored and operations | 0.07 USD for December to date; 451,535 Silver rows across 7 entities, stored as Parquet |
| Azure Monitor metric alert on failed runs | Metric alert rule and email notifications | 0.00 USD so far in December (ADR 0011) |
| Managed identity, role assignments | No charge | None |
| GitHub Actions (`ci.yml`) | Free for standard runners in public repositories | None; see https://docs.github.com/en/actions/concepts/billing-and-usage |

Not measured separately: serverless SQL queries over `03-curated` and Power BI refreshes. The Power BI report is now in `powerbi/`, but no cost figure is recorded for it.

## 3. Cost Controls in Place

| Control | Effect |
|---|---|
| Pool auto-pause after 5 idle minutes | An idle pool stops billing |
| Small node size, one entity per notebook run | Short sessions, no large cluster |
| Stop the notebook session after use | Lets the pool pause sooner than waiting for auto-pause |
| Isolated first Gold run (`06-tmp/gold_smoke_test`) before the production write | A mistake is caught on a throwaway path, not rebuilt in `03-curated` |
| Parquet with `batch_date` partitions | Re-runs overwrite one partition; reads touch only the needed batch |
| Dedicated SQL pool paused after its load run | It bills 1.51 USD per hour while resumed, the highest rate in the project, so pausing it stops the largest single cost |
| Budget `retail-budget` on resource group `rg-retail-data-platform`: 20 USD, monthly reset, alerts on actual cost at 50 percent (10 USD), 80 percent (16 USD) and 100 percent (20 USD), email only, created 2026-11-01 | Notifies the owner; it does not stop resources |
| Read-only CI on a public repository | No cost |

Limits of these controls: the budget alert is a notification, not a cap, and there is no action group, so nothing stops automatically. It covers the project resource group only; the subscription has no budget. The budget was created on 2026-11-01, before the spend recorded in section 1, so it has covered the whole project. On the 2026-12-09 reading December to date is 10.86, so the 50 percent threshold has been crossed and the 80 percent threshold has not.

## 4. How to Refresh This Report

1. Azure portal > Cost Management > Cost analysis, scope: resource group `rg-retail-data-platform`.
2. Set the date range to the whole project and group by Service name.
3. Add a row to the table in section 1 with the date, the total and the Synapse and storage amounts.
4. Check again after every Spark session, and wait a few hours before treating a figure as final.

## 5. Recommendations

- Before submission, read Cost analysis once more and add a row to section 1 if the figure has changed.
- When the project is finished, delete the Spark pool (and the workspace if it is not needed) and keep only what must stay; storage alone costs cents.
- The orchestration pipeline `pl_retail_end_to_end` was added on 2026-12-04 (Phase 7). It is triggered by hand, with no schedule. A run costs the Spark session time on `sparkretail`; measure it in Cost analysis after a run (section 4). Since 2026-12-09 the first activity is `11_ingest_from_source`, so a run now covers 8 activities and about 16.5 minutes.
- The largest single lever is the Spark pool: it bills while it runs, and a stopped pool bills nothing. Auto-pause is set to 5 minutes, so the cost of a run is roughly its session time plus the idle minutes that follow it. The 2026-12-09 run was 16m29s across 8 activities on the Small pool (4 vCores / 32 GB) with 2 executors.
- The forecast of 44.40 USD is above the 20 USD budget, and the budget only notifies. The submission is due on 2026-12-10; after it no further Spark session is needed, so the pool can be deleted then, which ends the Synapse compute line.
- The dedicated SQL pool bills 1.51 USD per hour at DW100c while it is resumed (list price, Poland Central), so the 2026-12-04 load run cost 2.00 USD for about 1.3 hours. Left resumed, the pool would use what is left of the 20 USD monthly budget, 9.14 USD on the 2026-12-09 reading, in about 6 hours; from a zero start the whole budget is about 13 hours of running. Confirm `sqlpoolretail` shows Paused after every use.
