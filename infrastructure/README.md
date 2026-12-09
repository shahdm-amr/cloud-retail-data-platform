# Infrastructure: resource inventory and access

This folder records the Azure environment of the Cloud Retail Data Platform: what
exists, how it is configured, and who can reach it. It is the evidence for the
infrastructure and security part of the project.

Verified in the Azure portal on 2026-12-05: the resource group held exactly four
resources, and all four are in Poland Central. Settings below come from the
repository's own verified documents (`docs/security.md`, `README.md`, the ADRs),
checked in the portal on 2026-11-29. Anything that changes after that date has to
be re-checked in the portal before it is edited here.

Amendment 2026-12-08: the count of four above was read on 2026-12-05. The action group
`ag-retail-alerts` and the metric alert rule `alert-retail-pipeline-failed` were added to
the group on 2026-12-08 (ADR 0011, `docs/monitoring.md` sections 9 to 16), so the group
holds six resources. The four original resources are still in Poland Central and the
alert rule is region Global. The group has not been re-read in the portal since
2026-12-05.

## 1. Resource inventory

Region: Poland Central for the resource group and for the four resources read on
2026-12-05; the metric alert rule added on 2026-12-08 is region Global.

| Resource | Type | Name | Configuration |
| --- | --- | --- | --- |
| Resource group | Resource group | `rg-retail-data-platform` | Holds the six resources below |
| Data lake | Storage account, StorageV2, hierarchical namespace on | `stretaildatalake01` | Container `retail-data`, zones `01-raw`, `02-processed`, `03-curated`, `04-quarantine`, `05-audit` |
| Analytics workspace | Synapse workspace | `synapse-retail-mwd` | Managed identity used by all notebooks |
| Spark pool | Apache Spark pool inside the workspace | `sparkretail` | Node size Small, auto-pause after 5 minutes (ADR 0006) |
| Dedicated SQL pool | Dedicated SQL pool inside the workspace | `sqlpoolretail` | DW100c, kept paused so it bills nothing while idle (ADR 0010) |
| Action group | Azure Monitor action group | `ag-retail-alerts` | One email receiver, the project owner; address not recorded here (ADR 0011) |
| Metric alert rule | Azure Monitor metric alert rule | `alert-retail-pipeline-failed` | Fires on a pipeline run that ends Failed; region Global (ADR 0011) |

Three things the project depends on do not appear as resources in the resource group,
so they have no row in the table above. Each is absent for its own reason: the serverless
SQL database lives inside the workspace's built-in serverless pool, the pipeline is a
workspace artifact, and the budget is a Cost Management object at resource group scope.
Azure lists none of the three in the group's resource list.

| Artifact | Where it lives | Configuration |
| --- | --- | --- |
| Serverless SQL database | Built-in serverless pool of `synapse-retail-mwd`, database `retail_dw`, schema `bi` | Views over the Gold Parquet files, zero cost when idle, the default serving layer |
| Pipeline | Workspace artifact of `synapse-retail-mwd`, named `pl_retail_end_to_end` | Runs `11_ingest_from_source` first, then notebooks 00 and 02 to 07, in order, triggered by hand, no schedule |
| Budget | Cost Management, scope of the resource group, named `retail-budget` | 20 USD per month, alerts at 50, 80 and 100 percent, no action group |

## 2. Identity and access

Access has two layers: management plane (who can change resources) and data
plane (who can read and write the data). The role matrix is in
`permissions_matrix.md` in this folder, as the single copy, so nothing about
roles is repeated here.

Notebooks reach the lake over ABFSS with the workspace managed identity. No
account keys, connection strings or SAS tokens are stored in this repository
(ADR 0002).

## 3. Storage account settings

| Setting | Value |
| --- | --- |
| Account kind | StorageV2, hierarchical namespace enabled (ADLS Gen2) |
| Secure transfer required | Enabled, HTTPS only |
| Minimum TLS version | 1.2 |
| Blob anonymous access | Disabled |
| Storage account key access | Enabled |
| Public network access | Enabled from all networks |
| Private endpoints | None |
| Network security perimeter | None associated |

## 4. Cost controls

Three things keep the project inside a student budget:

1. `sparkretail` auto-pauses five minutes after the last job, so idle time is
   not billed.
2. `sqlpoolretail` (DW100c) is paused outside demonstrations, so it bills
   nothing while idle.
3. `retail-budget` emails the owner at 50, 80 and 100 percent of 20 USD. It only
   notifies; it does not stop resources.

Actual cost readings are kept in `docs/cost_report.md`, with the date of each
reading, because cost is a snapshot and not a property of the design.

## 5. Known limitations and hardening path

The project runs on an Azure for Students subscription, so the current setup
favours team access and low cost. For production:

1. Disable storage account key access and rely on Microsoft Entra ID only.
2. Restrict public network access, or add private endpoints for storage and
   Synapse.
3. Replace broad Contributor roles with narrower roles per member.
4. Review role assignments on a schedule and remove access when someone leaves.
5. Enable Microsoft Defender for Cloud for the storage account.

These are recorded in `docs/security.md`, section 4.

## 6. What is deliberately not in this folder

No subscription ID, no tenant ID, no object IDs, no email addresses, no keys, no
connection strings, no SAS tokens. Resource names and role names are enough to
describe the environment, and they are already public in the README.

## 7. Related documents

- `resource_inventory.md`: the list of what exists, one row per resource, with where each fact is proven.
- `configuration_template.md`: every setting, with the value this project uses and where it is proven.
- `docs/security.md`: the full security write-up, section by section.
- `docs/cost_report.md`: cost readings and the controls that keep them low.
- `docs/adr/0002-managed-identity-no-secrets.md`: why there are no secrets.
- `docs/adr/0006-small-spark-pool-auto-pause.md`: the Spark pool sizing.
- `docs/adr/0010-dedicated-sql-pool-warehouse.md`: the dedicated pool decision.
- `README.md`, architecture section: the same environment in prose.

## 8. How to keep this current

When a resource is added, changed or removed: verify the change in the Azure
portal, update the table here, and add a dated line to `docs/security.md` if the
change touches access or security. If the change is a decision, write an ADR
rather than editing an existing one.
