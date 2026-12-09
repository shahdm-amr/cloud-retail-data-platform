# Resource inventory

The short list of what exists in the Azure environment of the Cloud Retail Data
Platform: one row per resource, the settings that matter, and where each fact is
proven in this repository.

This file is the list. It is not a configuration guide: `configuration_template.md`
in this folder carries every setting one by one, with the placeholder and the value in
use, and how to rebuild the environment. Roles are in `permissions_matrix.md`, which is
the single copy of the role matrix.

Verified in the Azure portal on 2026-12-05: the resource group held exactly four
resources, and all four are in Poland Central. Settings below were read from the
committed screenshots under `docs/screenshots/` and from the repository's own verified
documents. Nothing here was read from the portal while writing this file.

Amendment 2026-12-08: the count of four above was read on 2026-12-05, before the
monitoring work of 2026-12-08. Two Azure Monitor resources were added to the group that
day, the action group `ag-retail-alerts` and the metric alert rule
`alert-retail-pipeline-failed` (ADR 0011, `docs/monitoring.md` sections 9 to 16), so the
group holds six resources. The four original resources are still in Poland Central and
the alert rule is region Global. The group has not been re-read in the portal since
2026-12-05, so the two new rows below record what their creation pages and the action
group notification state, not a fresh portal listing.

## 1. Scope

| Item | Value | Proven in |
| --- | --- | --- |
| Subscription type | Azure for Students | `docs/security.md`, section 4 |
| Resource group | `rg-retail-data-platform` | `docs/screenshots/01-resource-group-overview.jpg`; ADR 0001 |
| Region | Poland Central for the group and for the four resources read on 2026-12-05; the metric alert rule added on 2026-12-08 is region Global | `docs/screenshots/01-resource-group-overview.jpg`; `docs/cost_report.md` |
| Resources in the group | six: the four read on 2026-12-05, plus two Azure Monitor resources added on 2026-12-08 | `docs/screenshots/01-resource-group-overview.jpg`; `docs/monitoring.md`, sections 10 to 16 |
| Subscription ID, tenant ID | not recorded, deliberately | `permissions_matrix.md`, section 4 |

## 2. Resources in the resource group

Six rows: the four read on 2026-12-05, in the order the portal lists them, then the two
Azure Monitor resources added on 2026-12-08. The settings column names only what
matters for this project; the full configuration is in `configuration_template.md`.

| Resource | Type | Name | Settings that matter | Proven in |
| --- | --- | --- | --- | --- |
| Data lake | Storage account, StorageV2 with hierarchical namespace on (ADLS Gen2) | `stretaildatalake01` | Locally redundant, TLS 1.2, secure transfer required, blob anonymous access disabled, key access enabled, public network access from all networks, no private endpoints | `docs/screenshots/03-storage-account.jpg`; `docs/security.md`, section 2 |
| Analytics workspace | Synapse workspace | `synapse-retail-mwd` | Its managed identity is what the notebooks and the SQL scripts use to reach the lake; DFS endpoint `https://stretaildatalake01.dfs.core.windows.net` | `docs/screenshots/06-synapse-workspace.jpg`; ADR 0002 |
| Spark pool | Apache Spark pool inside the workspace | `sparkretail` | Memory Optimized, node size Small (4 vCores, 32 GB), autoscale disabled on 3 nodes, auto-pause after 5 idle minutes | `docs/screenshots/05-spark-pool.jpg`; ADR 0006 |
| Dedicated SQL pool | Dedicated SQL pool inside the workspace | `sqlpoolretail` | DW100c, the smallest size; resumed only for a load run and paused after it; the pool is its own database and holds the 5 Gold tables | `docs/screenshots/01-resource-group-overview.jpg`; `docs/run_results/sqlpool_paused.png`; ADR 0010 |
| Action group | Azure Monitor action group | `ag-retail-alerts` | One email receiver, the project owner; the address is not recorded in this repository; no other action type | `docs/monitoring.md`, section 11; ADR 0011 |
| Metric alert rule | Azure Monitor metric alert rule | `alert-retail-pipeline-failed` | Signal `IntegrationPipelineRunsEnded`, dimension `Result = Failed`, Total greater than 0, every 1 minute over 5 minutes, severity 2, region Global, action group `ag-retail-alerts` | `docs/monitoring.md`, sections 10 and 16; ADR 0011 |

The storage account holds one container used by the project:

| Item | Name | Contents | Proven in |
| --- | --- | --- | --- |
| Container | `retail-data` | Zones `01-raw`, `02-processed`, `03-curated`, `04-quarantine`, `05-audit`, plus `06-tmp` and `synapse` | `docs/screenshots/04-containers.jpg`; `docs/data/data_contract.md`, section 6 |

## 3. Artifacts used by the project that are not resources in the group

Azure does not create these as resources in the resource group, so they have no row
above, but the project depends on them.

| Artifact | Where it lives | What it is | Proven in |
| --- | --- | --- | --- |
| Serverless SQL database | Built-in serverless pool of `synapse-retail-mwd`: database `retail_dw`, schema `bi` | External tables and views over the Gold Parquet in `03-curated`; the default serving layer for Power BI, with no cost while idle | `sql/01_database_setup.sql`; `README.md`, serving bullet |
| Pipeline | Workspace artifact of `synapse-retail-mwd`, named `pl_retail_end_to_end` | Runs `11_ingest_from_source` first, then notebooks 00 and 02 to 07, in order, triggered by hand, no schedule | `pipelines/pl_retail_end_to_end.json`; `pipelines/pipeline_documentation.md`, section 12 |
| Notebooks | Workspace artifacts, numbered 00 to 08 | The Spark jobs the pipeline and the recorded runs use | `notebooks/` |
| Budget | Cost Management, scope of the resource group, named `retail-budget` | 20 USD per month, resets monthly, alerts on actual cost at 50, 80 and 100 percent, email only, no action group; created 2026-11-01, expires 2028-10-31 | `docs/screenshots/07-budget.jpg`; `docs/cost_report.md`, section 3 |
| Linked services | none | The notebooks and the SQL scripts reach the lake over ABFSS with the workspace managed identity, so no linked service name exists to list | `configuration_template.md`, section 13 |

## 4. What is not recorded here

Listed so the gaps are visible rather than filled in:

- Subscription ID, tenant ID, object IDs and the SQL admin username: excluded on purpose
  (`permissions_matrix.md`, section 4; the last note in `docs/screenshots/README.md`).
- Resource IDs of the six resources: not recorded anywhere in the repository.
- Creation dates of the storage account, the workspace, the Spark pool and the container:
  not recorded. The two dates that are recorded are the budget, created 2026-11-01, and
  the dedicated pool load run on 2026-12-04.
- The storage account access tier, the number of files in each zone, and whether
  diagnostic settings are turned on: not recorded.
- Whether Microsoft Defender for Cloud is enabled: not recorded. It sits on the hardening
  list in `docs/security.md`, section 4, which is a recommendation, not a setting in use.
- A live portal read taken while writing this file: none. The newest portal check behind
  these values is 2026-12-05.

## 5. How this list stays true

`infrastructure/README.md`, section 1 summarises the same six resources and is the
prose version of this table. When a resource is added, changed or removed, update both in
the same commit, following the process in that README, section 8. A change that is a
decision gets an ADR; the existing ADRs are not edited.
