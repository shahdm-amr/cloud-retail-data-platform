# Configuration template

Every setting needed to stand this environment up again, with the value this project
actually uses beside the placeholder. Read it two ways: as a template to fill in for a
new environment, and as the record of what was built here.

`infrastructure/README.md` describes what exists. This file describes how each piece is
configured, setting by setting, and where in the repository that value is proven.

## How to read this file

- `<like-this>` is a value that changes per environment. Replace it.
- The column **This project** is the value in use here, quoted from the file named in
  **Source**. Where the source is a screenshot under `docs/screenshots/`, the value was read
  off the page in that image. Where the source says "workspace Networking page, read
  2026-12-05", the owner read that value in the portal and no screenshot evidences it yet.
  A cell that says *not recorded, deliberately* is an identifier or an address the
  repository excludes on purpose; section 12 lists them.
- No secret, key, token or identifier that could be used to sign in belongs in this file.
  Section 12 lists what is left out on purpose.

## 1. Subscription and scope

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Subscription type | `<subscription-type>` | Azure for Students | `docs/security.md` section 4 |
| Subscription ID | `<subscription-id>` | not recorded, deliberately | `infrastructure/permissions_matrix.md` section 4 |
| Resource group | `<resource-group>` | `rg-retail-data-platform` | ADR 0001 |
| Region | `<region>` | Poland Central (portal), `polandcentral` (API and price queries) | ADR 0001, `docs/cost_report.md` |
| Resources in the group | six | storage account, Synapse workspace, Spark pool, dedicated SQL pool, action group `ag-retail-alerts`, metric alert rule `alert-retail-pipeline-failed` (the last two added 2026-12-08) | `infrastructure/README.md` section 1; ADR 0011 |

All six resources sit in the same resource group. The four read on 2026-12-05 are in
Poland Central; the metric alert rule added on 2026-12-08 is region Global.

Amendment 2026-12-08: the count was four when this file was written, read in the portal
on 2026-12-05. The action group `ag-retail-alerts` and the metric alert rule
`alert-retail-pipeline-failed` were added on 2026-12-08 (ADR 0011, `docs/monitoring.md`
sections 9 to 16), so the count is six. The group has not been re-read in the portal
since 2026-12-05.

## 2. Storage account

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Account name | `<storage-account>` | `stretaildatalake01` | ADR 0001 |
| Account kind | StorageV2 with hierarchical namespace | StorageV2 (general purpose v2), hierarchical namespace enabled (ADLS Gen2) | `docs/screenshots/03-storage-account.jpg` |
| Performance | Standard or Premium | Standard | `docs/screenshots/03-storage-account.jpg` |
| Redundancy | `<redundancy>` | Locally redundant storage (LRS) | `docs/screenshots/03-storage-account.jpg` |
| Default access tier | Hot, Cool or Cold | Hot | `docs/screenshots/03-storage-account.jpg` |
| Secure transfer required | Enabled | Enabled (require secure transfer for REST API operations) | `docs/screenshots/03-storage-account.jpg` |
| Minimum TLS version | 1.2 | Version 1.2 | `docs/screenshots/03-storage-account.jpg` |
| Blob anonymous access | Disabled | Disabled | `docs/screenshots/03-storage-account.jpg` |
| Storage account key access | `<enabled or disabled>` | Enabled (hardening path in `docs/security.md` section 5) | `docs/screenshots/03-storage-account.jpg` |
| Blob soft delete | `<days or disabled>` | Enabled (7 days) | `docs/screenshots/03-storage-account.jpg` |
| Container soft delete | `<days or disabled>` | Enabled (7 days) | `docs/screenshots/03-storage-account.jpg` |
| Versioning | Disabled | Disabled | `docs/screenshots/03-storage-account.jpg` |
| Change feed | Disabled | Disabled | `docs/screenshots/03-storage-account.jpg` |
| NFS v3 | Disabled | Disabled | `docs/screenshots/03-storage-account.jpg` |
| SFTP | Disabled | Disabled | `docs/screenshots/03-storage-account.jpg` |
| Infrastructure encryption | Disabled | Disabled | `docs/screenshots/03-storage-account.jpg` |
| Public network access | `<setting>` | Enabled, scope "Enable from all networks" | `docs/screenshots/03-storage-account.jpg` |
| Private endpoint connections | none | 0 | `docs/screenshots/03-storage-account.jpg` |
| Network routing | Microsoft or Internet routing | Microsoft network routing | `docs/screenshots/03-storage-account.jpg` |
| Endpoint type | Standard or PrivateLink | Standard | `docs/screenshots/03-storage-account.jpg` |
| Network security perimeter | none | None associated | `docs/security.md` section 2 |
| DFS endpoint | `https://<account>.dfs.core.windows.net` | `https://stretaildatalake01.dfs.core.windows.net` | `sql/02_external_data_source.sql` |

The hierarchical namespace is what makes the `abfss` paths in the notebooks work as real
folders (ADR 0001). A storage account without it will not run this project unchanged.

## 3. Container and folder layout

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Container | `<container>` | `retail-data` | ADR 0001 |
| Base path | `abfss://<container>@<account>.dfs.core.windows.net/` | `abfss://retail-data@stretaildatalake01.dfs.core.windows.net/` | `docs/data/silver_data_contract_en.md` section 2 |

| Zone | Path | Content | Source |
|---|---|---|---|
| Bronze | `01-raw/<group>/<file>.csv` | the 9 Olist CSV files, never modified | ADR 0001 |
| Silver | `02-processed/<group>/<entity>/` | typed, deduplicated Parquet, partitioned by `batch_date` | ADR 0001, ADR 0003 |
| Gold | `03-curated/` | `fact_sales`, `dim_product`, `dim_customer`, `dim_store`, `dim_date` | ADR 0001 |
| Quarantine | `04-quarantine/<group>/<entity>/` | rejected rows with `rejection_reason` | ADR 0004 |
| Audit | `05-audit/data_quality/` | ingestion validation, profiling, reconciliation and quality results | ADR 0001 |
| Scratch | `06-tmp/` | first Gold smoke test, and the Delta demo copy | ADR 0006, ADR 0009 |

The audit zone has four sub-paths, each written by one notebook:

| Sub-path | Written by | Source |
|---|---|---|
| `05-audit/data_quality/ingestion_validation/batch_date=<batch>` | notebook 00 | `notebooks/00_validate_ingestion.ipynb` |
| `05-audit/data_quality/profiling/entity=<entity>/batch_date=<batch>` | notebook 01, Part 1 | `notebooks/01_data_profiling.ipynb` |
| `05-audit/data_quality/reconciliation/entity=<entity>/batch_date=<batch>` | notebook 02 | `notebooks/02_bronze_to_silver.ipynb` |
| `05-audit/data_quality/results/entity=<entity>/batch_date=<batch>` | notebook 03 | `notebooks/03_data_quality.ipynb` |

`<group>` is one of `sales`, `products`, `customers`, `stores` or `pending`:

| Group | Entities and files |
|---|---|
| `sales` | `orders`, `order_items`, `order_payments` |
| `products` | `products`, `product_category_translation` |
| `customers` | `customers` |
| `stores` | `sellers` |
| `pending` | `order_reviews`, `geolocation` (out of scope, uploaded but not processed) |

Seven entities are processed. `geolocation` and `order_reviews` sit in `01-raw/pending/`
and are excluded unless `ALLOW_PENDING` is set to `True`.

The container also shows a `synapse` folder in `docs/screenshots/04-containers.jpg`.
Nothing in the repository says what created it or what it holds, so it is not part of the
documented layout and no notebook touches it.

## 4. Synapse workspace

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Workspace name | `<workspace>` | `synapse-retail-mwd` | ADR 0002 |
| Region | same as the resource group | Poland Central | ADR 0001, `docs/screenshots/README.md` row 01 |
| Managed identity | `<system-assigned or user-assigned>` | the workspace identity, used by every notebook and by the SQL layer | ADR 0002 |
| Managed identity object ID | `<object-id>` | not recorded, deliberately; the value was blanked from the workspace screenshot on 2026-12-06 | `infrastructure/permissions_matrix.md` section 4 |
| Managed virtual network | No | No | `docs/screenshots/06-synapse-workspace.jpg` |
| Primary ADLS Gen2 account | `https://<account>.dfs.core.windows.net` | `https://stretaildatalake01.dfs.core.windows.net` | `docs/screenshots/06-synapse-workspace.jpg` |
| Primary ADLS Gen2 file system | `<container>` | `retail-data` | `docs/screenshots/06-synapse-workspace.jpg` |
| SQL admin username | `<admin user>` | `sqladminuser`, read from `docs/screenshots/06-synapse-workspace.jpg` before the username was blanked from that image on 2026-12-06 | recorded during the build; the image no longer shows it |
| Dedicated SQL endpoint | `<workspace>.sql.azuresynapse.net` | `synapse-retail-mwd.sql.azuresynapse.net` | `docs/screenshots/06-synapse-workspace.jpg` |
| Serverless SQL endpoint | `<workspace>-ondemand.sql.azuresynapse.net` | `synapse-retail-mwd-ondemand.sql.azuresynapse.net` | `docs/screenshots/06-synapse-workspace.jpg` |
| Development endpoint | `https://<workspace>.dev.azuresynapse.net` | `https://synapse-retail-mwd.dev.azuresynapse.net` | `docs/screenshots/06-synapse-workspace.jpg` |
| Client IP firewall rules | `<count>`, each allowing `<one address or a range>` | Two rules, each allowing a single address. Rule names and addresses are not published (section 12); they are read on the workspace Networking page | workspace Networking page, read 2026-12-05 |
| Allow Azure services and resources to access this workspace | unchecked | Unchecked | workspace Networking page, read 2026-12-05 |
| Allow Azure Synapse Link for Azure SQL Database to bypass firewall rules | unchecked | Unchecked | workspace Networking page, read 2026-12-05 |

The client IP rules are for clients outside the workspace, such as Power BI Desktop on a
laptop. Notebooks run inside the workspace and reach the lake over ABFSS with the managed
identity, so they do not depend on them. To read the rules: portal.azure.com, search
`synapse-retail-mwd` in the top search bar, open the workspace, left menu under Security,
click Networking. The page opens on Public network access with the client IP firewall table
under it, one row per rule showing Rule name, Start IP and End IP.

## 5. Spark pool

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Pool name | `<spark-pool>` | `sparkretail` | ADR 0006 |
| Node size family | `<family>` | Memory Optimized | `docs/screenshots/05-spark-pool.jpg` |
| Node size | Small | Small (4 vCores / 32 GB) | `docs/screenshots/05-spark-pool.jpg` |
| Node count | `<number>` | 3 nodes, fixed | `docs/screenshots/05-spark-pool.jpg` |
| Autoscale | Disabled or a min and max range | Disabled, so the pool runs a fixed 3 nodes and there is no range | `docs/screenshots/05-spark-pool.jpg` |
| Dynamic executor allocation at pool level | `<enabled or disabled>` | Disabled | `docs/screenshots/05-spark-pool.jpg` |
| Automatic pause | Enabled | Enabled | `docs/screenshots/05-spark-pool.jpg` |
| Idle minutes before pause | `<minutes>` | 5 | `docs/screenshots/05-spark-pool.jpg` |
| Apache Spark version | `<version>` | 3.5 | `docs/screenshots/05-spark-pool.jpg` |
| Delta Lake version | `<version>` | 3.2 (built into the runtime, nothing to install) | `docs/screenshots/05-spark-pool.jpg` |
| Python version | `<version>` | 3.11 | `docs/screenshots/05-spark-pool.jpg` |
| Scala version | `<version>` | 2.12.17 | `docs/screenshots/05-spark-pool.jpg` |
| Java version | `<version>` | 11 | `docs/screenshots/05-spark-pool.jpg` |
| R version | `<version>` | 4.4.1 | `docs/screenshots/05-spark-pool.jpg` |

Two settings look like a contradiction with the pipeline and are not, because they live at
different levels. At pool level the page shows 3 fixed nodes with autoscale and dynamic
executor allocation both Disabled. At activity level the pipeline asks for a Small driver
and executors at 4 vCores / 28 GB, the figure its Settings shows, with dynamic allocation
of 1 to 2 executors (`pipelines/pipeline_documentation.md` section 12). The pool decides how
many nodes exist; the activity decides how the work is spread over them. The 32 GB above is
the pool node as the pool page reports it; the 28 GB is the same Small size as the activity
Settings reports it.

## 6. Serving layer

Serverless SQL pool, always available and zero cost when idle:

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Pool | built-in serverless | Built-in | `sql/01_database_setup.sql` |
| Database | `<database>` | `retail_dw` | `sql/01_database_setup.sql` |
| Collation | `<collation>` | `Latin1_General_100_BIN2_UTF8` | `sql/01_database_setup.sql` |
| Schema for views | `<schema>` | `bi` | ADR 0010 |
| Credential | `<credential>` | `cred_workspace_identity`, identity `Managed Identity` | `sql/01_database_setup.sql` |
| External data source | `<data source>` | `ds_gold_curated` pointing at `03-curated` | `sql/02_external_data_source.sql` |
| Master key | generated at run time | generated with `NEWID()`, nothing typed, nothing stored | `sql/01_database_setup.sql` |

Dedicated SQL pool, physical warehouse, kept paused:

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Pool name | `<dedicated-pool>` | `sqlpoolretail` | ADR 0010 |
| Service level | smallest | DW100c | ADR 0010 |
| State | paused except during a load | Paused | ADR 0010 |
| List price | `<price per hour>` | 1.51 USD per hour in Poland Central | ADR 0010 |
| Load script | `<script>` | `sql/07_dedicated_pool_load.sql` | ADR 0010 |

## 7. Access

| Assignment | Placeholder | This project | Source |
|---|---|---|---|
| Workspace managed identity to storage | Storage Blob Data Contributor at storage account scope | the same, on `stretaildatalake01` | ADR 0002, `infrastructure/permissions_matrix.md` section 2 |
| Team management plane | Contributor at resource group scope | 5 team members, inherited | `infrastructure/permissions_matrix.md` section 1 |
| Team data plane | Storage Blob Data Contributor | 6 team members | `infrastructure/permissions_matrix.md` section 2 |
| Local ingestion script | environment variables or an Azure login | the same, no stored credential | ADR 0002 |

The role matrix has one copy, in `infrastructure/permissions_matrix.md`. This template does
not repeat it, so there is nothing here to drift.

## 8. Notebook parameters

The account and container are set once per notebook, in the first code cell, and nowhere
else in the code. Two naming conventions exist in the repository, and a new notebook should
follow whichever family it belongs to:

| Notebooks | Parameter names |
|---|---|
| 00, 01, 02, 03, 07 | `ABFSS_ACCOUNT`, `ABFSS_CONTAINER` |
| 04, 05, 06, 08 | `STORAGE_ACCOUNT`, `CONTAINER` |

| Parameter | Placeholder | This project | Used by |
|---|---|---|---|
| `ABFSS_ACCOUNT` | `<storage-account>` | `stretaildatalake01` | 00, 01, 02, 03, 07 |
| `ABFSS_CONTAINER` | `<container>` | `retail-data` | 00, 01, 02, 03, 07 |
| `STORAGE_ACCOUNT` | `<storage-account>` | `stretaildatalake01` | 04, 05, 06, 08 |
| `CONTAINER` | `<container>` | `retail-data` | 04, 05, 06, 08 |
| `BATCH_DATE` | `<YYYY-MM-DD>` | `2026-01-01` | 00, 01, 02, 03, 04, 05, 07 |
| `ENTITY` | `<entity>` | `orders` | 01, 02, 03 |
| `TS_FMT` | `<spark date format>` | `yyyy-MM-dd HH:mm:ss` | 01, 02, 03 |
| `ALLOW_PENDING` | `False` | `False` | 01, 02, 03 |
| `FORCE_RERUN` | `False` | `False` (set `True` to reprocess a finished batch) | 02 |
| `RAISE_ON_FAIL` | `False` | `False` (set `True` to make notebook 07 fail on any FAIL or NOT RUN) | 07 |
| `ENTITIES` | the 7 processed entities | `orders`, `order_items`, `order_payments`, `customers`, `products`, `sellers`, `product_category_translation` | 07 |
| `OLIST_RAW_DIR` | `<folder with the 9 CSVs>` | unset, falls back to `data/raw` | 01, Part 2, local only |
| `UNKNOWN_KEY` | `-1` | `-1`, the Unknown member key in every dimension | 04 |
| Gold source and target | `03-curated/fact_sales`, `06-tmp/delta_demo/fact_sales` | the same | 08 |

Notebooks 06 and 08 carry no batch parameter: they read Gold, which holds one batch
because the Gold build overwrites it (ADR 0003).

## 9. Batch convention

| Item | Rule | Source |
|---|---|---|
| Batch key | `batch_date` as `YYYY-MM-DD`, set in the parameters cell | ADR 0003 |
| First and recorded batch | `2026-01-01` | `docs/data/silver_data_contract_en.md` section 3 |
| Partition column | `batch_date`, no leading underscore (Spark hides underscore directories) | ADR 0003 |
| Write mode | `partitionOverwriteMode = dynamic`, so a re-run replaces only that batch | ADR 0003 |
| Unit of run | one entity per run | contract section 3 |
| Reading rule | consumers always filter one `batch_date` | ADR 0003 |
| Gold | rewritten with overwrite and deterministic keys, so a re-run gives the same result | ADR 0003, ADR 0005 |

## 10. Pipeline

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Pipeline name | `<pipeline>` | `pl_retail_end_to_end` | ADR 0008 |
| Activities | `<notebooks in order>` | 00, 02, 03, 04, 05, 06, 07 with On-success links | ADR 0008 |
| Parameters passed | `<parameters>` | `ENTITY = orders`, `BATCH_DATE = 2026-01-01` on activities 02 and 03 only | `pipelines/pipeline_documentation.md` section 12 |
| Trigger | manual | manual, no schedule | ADR 0008 |
| Spark settings per activity | pool and driver and executor size | `sparkretail`, Small driver and executors, dynamic allocation 1 to 2 executors | `pipelines/pipeline_documentation.md` section 12 |
| Exported definition | `<file>` | `pipelines/pl_retail_end_to_end.json` | `pipelines/pipeline_documentation.md` section 12 |

Notebook 01 is deliberately outside the pipeline: its Part 2 is local pandas code and would
fail in a pipeline run (ADR 0008).

## 11. Budget and cost guardrails

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Budget name | `<budget>` | `retail-budget` | `docs/screenshots/07-budget.jpg` |
| Scope | subscription, resource group or billing account | Resource group `rg-retail-data-platform`, no filters | `docs/screenshots/07-budget.jpg`, `docs/cost_report.md` section 3 |
| Amount | `<amount>` | 20.00 USD | `docs/screenshots/07-budget.jpg` |
| Period | monthly | Resets monthly | `docs/screenshots/07-budget.jpg` |
| Alerts | 50, 80 and 100 percent of the amount | 50 percent 10 USD, 80 percent 16 USD, 100 percent 20 USD, all on actual cost | `docs/screenshots/07-budget.jpg` |
| Action group | none | None on all three alerts, so nothing is stopped | `docs/screenshots/07-budget.jpg` |
| Spark pool pause | 5 idle minutes | 5 minutes | `docs/screenshots/05-spark-pool.jpg` |
| Dedicated pool | paused outside a load | paused | ADR 0010 |

The budget page settles the scope: its own Scope field reads `rg-retail-data-platform`
(Resource group), with Filters `-`, which is what ADR 0006 and `docs/cost_report.md`
section 3 record. The creation date on the page is 11/1/2026, which the ADR 0006 amendment
of 2026-12-06 records.

The budget warns; it does not cap. What keeps spend down is the pool auto-pause, the paused
dedicated pool, and stopping a session when the work is done.

## 12. Left out on purpose

These are never written here or in any other tracked file: the subscription ID, tenant ID,
object IDs, email addresses, account keys, SAS tokens, connection strings and passwords
(`infrastructure/permissions_matrix.md` section 4, ADR 0002). The master key of `retail_dw`
is generated at run time and never stored (`sql/01_database_setup.sql`).

The workspace client IP firewall is a deliberate exclusion, not a gap. The workspace holds
two client IP rules, each allowing a single address. Their names and the addresses are not
recorded here because this repository is public and those addresses identify people. The
fact that the rules exist and why they exist is recorded in section 4; the values are read
on the workspace Networking page when they are needed, and a rebuild adds them from
`powerbi/README.md` step 1 without copying them into a file.

## 13. Named by the plan, absent from the repository

These came up while writing this template. Each one is a gap in the repository, not a value
that was left blank by accident. None of them is filled with a guess.

1. `infrastructure/deployment/` appears in the project plan's folder tree. The folder does
   not exist in the repository, and there is no infrastructure-as-code, template or
   deployment script anywhere. Every resource was created by hand in the Azure portal. This
   template is the closest thing to a rebuild record, and it is a description, not a script.
2. Linked services are a Member 3 task in the plan. The repository records none, and no
   linked service name exists to record. The notebooks reach the lake over ABFSS with the
   managed identity, and the SQL layer uses a database scoped credential with the same
   identity. If the reviewer asks for linked services by name, that is a decision to make
   about whether to add them at all.
3. Public network access is enabled on both the storage account and the workspace, so a
   rebuild that copies only this file will reach the lake from inside Azure and may not
   reach it from a laptop until a client IP rule is added (section 4).
4. The `synapse` folder in the container appears in the container screenshot and is not
   documented anywhere.
5. Nothing records whether the student subscription allowed every resource on the first
   attempt, or which quotas applied. If a rebuild is ever needed, expect the dedicated SQL
   pool creation to be the step that can be refused.

## 14. Rebuild order

The order the repository's own documents imply, for a new environment:

1. Create the resource group and the storage account with hierarchical namespace, in the
   chosen region (ADR 0001).
2. Create the container and the five zones, plus `06-tmp` (ADR 0001).
3. Create the Synapse workspace in the same region (ADR 0002).
4. Create the Spark pool with automatic pause (ADR 0006).
5. Assign Storage Blob Data Contributor on the storage account to the workspace managed
   identity, before running any notebook (ADR 0002).
6. Upload the 9 CSV files into `01-raw/<group>/` (`data/README.md`).
7. Set the parameters in each notebook, then run 00, 01, 02, 03 for the entities, then 04
   and 05, then 06 and 07 (contract section 3, `notebooks/README.md`).
8. Run `sql/01` to `sql/05` for the serverless layer, and `sql/07` only if a physical
   warehouse is needed, pausing the dedicated pool in the same sitting (ADR 0010).
9. Create `pl_retail_end_to_end` from the exported definition (ADR 0008).
10. Set the budget and its alerts (ADR 0006).
11. Create the action group and the metric alert rule from section 15, confirm the receiver
    verification message before relying on delivery, then prove the chain with the
    temporary failing pipeline in `docs/monitoring.md` section 12 (ADR 0011).

## 15. Alerting

Added 2026-12-08. When a pipeline run ends Failed, one Azure Monitor metric alert rule and
one action group email the project owner. The behaviour, the runbook and the end-to-end
verification are in `docs/monitoring.md`, sections 9 to 16, and the decision is ADR 0011.
This section is the settings list, so a rebuild can recreate the alerting.

### 15.1 Action group

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Action group name | `<action-group>` | `ag-retail-alerts` | `docs/monitoring.md` section 11; ADR 0011 |
| Resource group | `<resource-group>` | `rg-retail-data-platform` | `docs/monitoring.md` section 11; ADR 0011 |
| Name Azure uses in its own notifications | `<name>` | `retailalerts` | action group notification email, 2026-12-08 |
| Notification type | email, SMS, voice, push, webhook | Email only | `docs/monitoring.md` section 11 |
| Receivers | `<count>` | one, the project owner's address; the address is not recorded in this repository (section 12) | `docs/monitoring.md` section 11 |
| Receiver verification | verified or not | Required before any mail is delivered. Azure sends a message headed "Action required: Verify your email for Azure Monitor action group", and until its link is confirmed the rule fires and no email is sent, with no error shown. Confirmed 2026-12-08 at 12:29 UTC | `docs/monitoring.md` sections 11 and 16 |
| Actions | webhook, Logic App, ITSM, Automation runbook | None. The alert informs a person and does not act on the failure | `docs/monitoring.md` section 11; ADR 0011 |

### 15.2 Metric alert rule

| Setting | Placeholder | This project | Source |
|---|---|---|---|
| Rule name | `<alert-rule>` | `alert-retail-pipeline-failed` | `docs/monitoring.md` section 10; ADR 0011 |
| Resource group | `<resource-group>` | `rg-retail-data-platform` | `docs/monitoring.md` section 10; ADR 0011 |
| Target scope | `<resource>` | the Synapse workspace `synapse-retail-mwd` | Alert rules list, Target scope column, read in the portal 2026-12-08; `docs/monitoring.md` section 10 |
| Target resource type | `<resource-type>` | Synapse workspace, `Microsoft.Synapse/workspaces` | Alert rules list, read in the portal 2026-12-08; `docs/monitoring.md` section 10 |
| Signal | `<metric>` | `IntegrationPipelineRunsEnded`, shown in the portal as "Pipeline runs ended" | Microsoft Learn, Supported metrics for Microsoft.Synapse/workspaces; `docs/monitoring.md` section 10 |
| Dimension filter | `<dimension> = <value>` | `Result = Failed`; the other values are excluded | `docs/monitoring.md` section 10 |
| Aggregation | `<aggregation>` | Total (Sum) | `docs/monitoring.md` section 10 |
| Operator | `<operator>` | Greater than | `docs/monitoring.md` section 10 |
| Threshold | `<threshold>` | 0 | `docs/monitoring.md` section 10 |
| Evaluation frequency | `<frequency>` | 1 minute | `docs/monitoring.md` section 10 |
| Aggregation granularity, the lookback | `<window>` | 5 minutes | `docs/monitoring.md` section 10 |
| Severity | `<severity>` | 2 - Warning | `docs/monitoring.md` section 10 |
| Region | `<region>` | Global | `docs/monitoring.md` section 10 |
| Enabled | on or off | On creation | `docs/monitoring.md` section 10 |
| Automatically resolve alerts | on or off | On | `docs/monitoring.md` section 10 |
| Action group | `<action-group>` | `ag-retail-alerts` (section 15.1) | `docs/monitoring.md` section 10 |
| Description | `<description>` | Fires when a retail data pipeline run ends with Result = Failed. Action group ag-retail-alerts emails the owner. | Review and create page, read in the portal 2026-12-08; `docs/monitoring.md` section 10 |
| Cost basis | `<free units>` | One metric time series and one email per fire, inside the 10 free metric time series and the 1,000 free emails per month | `docs/monitoring.md` section 15; Azure Monitor pricing |

The rule and the action group were created on 2026-12-08 and proved end to end the same day
with a temporary failing pipeline that was deleted afterwards (`docs/monitoring.md`, sections
12 and 16). The only exclusion in this section is the receiver's address, which section 12
covers.
