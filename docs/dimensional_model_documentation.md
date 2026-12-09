# Dimensional Model Documentation
**Retail Data Platform - DEPI Graduation Project**
**Role: Member 5 - Data Modeling & Gold Engineer**
**Dataset: Olist Brazilian E-Commerce**

---

## 1. Design decisions (closed as implemented, 2026-12-03)

These decisions describe what `notebooks/04_silver_to_gold.ipynb` does today.

| # | Decision | Reason |
|---|----------|--------|
| 1 | **Dim_Store is built from Olist `sellers`** | Olist is a marketplace dataset with no physical stores. A seller is the closest concept to a store. The Power BI "Store Analysis" pages therefore read as seller analysis. |
| 2 | **Net Sales = item price** | Olist has no discount field. Freight is kept as a separate measure. If the team defines Net Sales differently (e.g. price + freight), only the `net_sales` expression in the build notebook changes. |
| 3 | **Canceled orders are excluded from the fact** | They carry no completed revenue. Team can relax this filter if they want a full order funnel. |
| 4 | **Grain = one row per order item** | The most detailed grain Olist supports; quantity is always 1 per row. |
| 5 | **Orphan foreign keys map to an Unknown member, never rejected** | Implemented in `notebooks/04_silver_to_gold.ipynb`. Keeps total sales unchanged. Current data has 0 orphans (Data Quality FK orphans = 0); this protects against future data changes. |
| 6 | **SCD Type 1 (overwrite) for all dimensions** | Olist is a static historical extract; no change tracking is required. The model can be upgraded to Type 2 later without changing the fact. |

Amendment 2026-12-08: decision 6 above still describes what `04_silver_to_gold.ipynb` does, and the dimensions in `03-curated/` are still Type 1. A Type 2 design for the three source-backed dimensions was added on 2026-12-08 and demonstrated on an isolated path: section 8 below, ADR 0012, and `notebooks/09_scd_type2_dimensions.ipynb`. Nothing in the published Gold layer changed.

## 2. Star schema overview

- **Fact table:** `Fact_Sales`
- **Dimensions:** `Dim_Date`, `Dim_Product`, `Dim_Customer`, `Dim_Store`
- **Surrogate keys:** deterministic `xxhash64` hash of the natural key. Re-running the same batch reproduces identical keys, so reloads are idempotent and never create duplicates.

- **Unknown member:** every dimension has one fixed row with surrogate key `-1` (`Dim_Product`: product_id `UNKNOWN`, category `Unknown`; `Dim_Customer` (customer_unique_id) and `Dim_Store` (seller_id): natural key `UNKNOWN`; `Dim_Date`: null date, labels `Unknown`). A fact row whose FK has no match in its dimension is assigned `-1`, so the fact keeps every row and sales sums equal Silver. Power BI shows these rows as `Unknown`.

See `star_schema_diagram.png` for the visual.

## 3. Fact_Sales

**Grain:** one row per order item (`order_id` + `order_item_id`).

| Column | Type | Description |
|--------|------|-------------|
| sales_key | bigint (PK) | Surrogate key: xxhash64(order_id, order_item_id) |
| date_key | int (FK) | To Dim_Date. The **order purchase date**: `order_purchase_timestamp` of the parent order, cast to a date, format yyyymmdd. Not the approval, shipping or delivery date. Dim_Date is generated from the min/max of this same column |
| product_key | bigint (FK) | To Dim_Product |
| customer_key | bigint (FK) | To Dim_Customer: xxhash64(customer_unique_id) of the order's customer |
| store_key | bigint (FK) | To Dim_Store (seller) |
| order_id | string | Degenerate dimension: natural order id |
| order_item_id | int | Item sequence within the order |
| quantity | int | Always 1 (Olist sells one unit per order item) |
| sales_amount | decimal(12,2) | Item price |
| freight_value | decimal(12,2) | Shipping charged on the item |
| net_sales | decimal(12,2) | = price (see decision 2) |
| order_status | string | Delivered, shipped, etc. (canceled excluded) |

## 4. Dimensions

### Dim_Date (generated)
Generated from the min/max of `order_purchase_timestamp`. One row per calendar day.

| Column | Type | Description |
|--------|------|-------------|
| date_key | int (PK) | yyyymmdd |
| date | date | Calendar date |
| year, quarter, month, day | int | Date parts |
| month_name, weekday | string | Labels for Power BI axes |

### Dim_Product (SCD Type 1)

| Column | Type | Description |
|--------|------|-------------|
| product_key | bigint (PK) | xxhash64(product_id) |
| product_id | string | Natural key |
| category | string | English category name (from translation table, falls back to Portuguese) |
| product_weight_g, product_length_cm, product_height_cm, product_width_cm | numeric | Physical attributes |

### Dim_Customer (SCD Type 1)

One row per real customer (`customer_unique_id`), as the Silver contract defines it. `customer_id` is the per-order id in Olist, so it is **not** kept in the dimension: keying on it would repeat the same person in several rows. `Fact_Sales` resolves it while loading (`orders.customer_id` joined to `customers.customer_id` to get `customer_unique_id`, then hashed). If a customer_unique_id appears with more than one geography, the row from the customer's most recent order is kept (ties broken by `customer_id`), so the key stays unique and the result is deterministic.


| Column | Type | Description |
|--------|------|-------------|
| customer_key | bigint (PK) | xxhash64(customer_unique_id) |
| customer_unique_id | string | Natural key: stable id of the real person across orders (per the Silver Data Contract v1.6) |
| customer_city, customer_state, customer_zip_code_prefix | string | Geography for regional analysis |

### Dim_Store (SCD Type 1, from sellers - decision 1)

| Column | Type | Description |
|--------|------|-------------|
| store_key | bigint (PK) | xxhash64(seller_id) |
| seller_id | string | Natural key |
| store_city, store_state, store_zip_code_prefix | string | Seller geography, renamed to store_* for the model |

## 5. Data quality & reconciliation rules

Implemented in `05_gold_reconciliation_tests.ipynb` (fails loudly on any violation). Items 1 and 7 were extended on 2026-12-09 (the `customer_unique_id` checks and `freight_value` in the null check); the other checks carry the 2026-11-30 run output, and the two extended ones have no Synapse run output yet:

1. **PK uniqueness** on all five Gold tables. **Natural key of Dim_Customer:** `customer_unique_id` is unique in Dim_Customer, and the Dim_Customer row count equals the distinct `customer_unique_id` count in Silver `customers/customers` for the same batch. The count comparison excludes the Unknown member (`customer_key = -1`): Dim_Customer holds 96,097 rows = 96,096 real customers + 1 Unknown, and Silver has 96,096 distinct ids, so counting the Unknown row would make the check fail on every run.
2. **Grain check:** no duplicate (order_id, order_item_id) in Fact_Sales.
3. **Referential integrity:** zero orphan FKs (fact anti-join each dimension = 0 rows). Each dimension must contain exactly one Unknown row (`-1`). The notebook also **reports** how many fact rows point to Unknown per key (expected 0). This count is informational and does not fail the run.
4. **Row-count reconciliation:** Fact_Sales rows = Silver order_items joined to non-canceled orders.
   - Worked on the 2026-01-01 batch: Silver order_items has 112,650 rows, of which 542 belong to the 461 canceled orders, leaving 112,108 in Fact_Sales. At order level, 99,441 Silver orders minus 775 orders with no items minus those 461 canceled orders leaves 98,205 distinct orders in the fact. The only filter is order_status != 'canceled' and no row is rejected.
   - **Only `canceled` is excluded. `unavailable` orders are in the fact table:** 7 items and 2,007.69 of revenue, next to `delivered`, `shipped`, `invoiced`, `processing` and `approved`. The per-status split is in `docs/insights.md` (section 5, "Order status mix and freight share", the `unavailable` row). Every status other than `canceled` counts as a sale in this model; a delivered-only view is a report filter on `order_status`, not a filter in the build.
5. **Revenue reconciliation:** sum(sales_amount) matches Silver within 0.01.
6. **Freight reconciliation:** sum(freight_value) matches Silver within 0.01.
7. **Null checks:** no null keys in the fact, and no null measures among `sales_amount`, `net_sales`, `freight_value` and `quantity`.

## 6. Build & storage layout

- Build: `04_silver_to_gold.ipynb` (PySpark, Synapse Spark pool; overwrite mode, idempotent).
- Storage account / container (per Silver Data Contract v1.6): `stretaildatalake01` / `retail-data` on ADLS Gen2.
- Silver batch consumed by both notebooks: `batch_date = 2026-01-01` (confirmed from the audit and reports).
- Silver inputs. Entity path is `02-processed/<group>/<entity>/` (Silver Data Contract v1.6 section on zones, and `silver_path()` in `02_bronze_to_silver.ipynb`). The notebook writes Parquet with `partitionBy("batch_date")`, so the physical folder is e.g. `02-processed/sales/orders/batch_date=2026-01-01/`. The `<group>` level is part of the path; a path without it (`02-processed/<entity>/batch_date=<batch>`) does not match the code. Paths used here:
  `02-processed/sales/orders`, `02-processed/sales/order_items`, `02-processed/products/products`,
  `02-processed/products/product_category_translation`, `02-processed/customers/customers`,
  `02-processed/stores/sellers`. Every Silver read filters on one `batch_date` so batches never mix.
- Gold output: Parquet in `03-curated/` (the first run used the isolated smoke-test path `06-tmp/gold_smoke_test/`; the production run wrote to `03-curated/` on 2026-11-30, last cell finished 14:07 UTC). The notebook's `RUN_TARGET` switch selects the target by name and asserts that only the production batch can reach `03-curated/`:
  `fact_sales/`, `dim_product/`, `dim_customer/`, `dim_store/`, `dim_date/`
- Consumption: Synapse serverless SQL external tables / views over `03-curated/`, then Power BI Import mode (Member 6).
- The 775 orders without items never enter Fact_Sales: the grain starts from `order_items`, so the inner join drops them (Silver contract decision 8 in section 15, satisfied by construction).

## 7. Run status

Built and verified on Synapse (Spark pool `sparkretail`) from the Silver batch `2026-01-01`, then published to `03-curated/` on **2026-11-30**. The production run started at 14:01 UTC and its last cell finished at 14:07 UTC (the Synapse run metadata saved in `notebooks/04_silver_to_gold.ipynb`, session 19). It already carried the `customer_unique_id` grain of Dim_Customer, which landed the same day in commit `819194b` (13:18 local): `dim_customer` came out 96,097 rows = 96,096 real customers + the Unknown member, and the earlier smoke-test run of the same code finished at 10:47 UTC. `05_gold_reconciliation_tests.ipynb` then ran at 14:12-14:14 UTC and passed every check it had at that point.

Observed results: `fact_sales` has 112,108 rows and 0 rows point to an Unknown dimension key. The Fact row count equals the Silver `order_items` count of non-canceled orders (112,108; Silver has 112,650 items in total), and `sum(sales_amount)` (13,496,408.43) and `sum(freight_value)` (2,241,259.09) match Silver.

No later run of notebook 04 is recorded: every commit after 2026-11-30 changes comments and markdown headers only, never the cells that read Silver and write Gold, so the saved outputs still describe the published tables. The `customer_unique_id` checks and the `freight_value` null check added to notebook 05 on 2026-12-09 still need one Synapse run to produce their PASS lines.

## 8. Slowly changing dimensions, Type 2 (design and run evidence, 2026-12-08)

Decision 6 in section 1 still describes the production build. This section records the Type 2 design added on 2026-12-08 and demonstrated by `notebooks/09_scd_type2_dimensions.ipynb` (ADR 0012). The dimensions in `03-curated/` are still Type 1.

### 8.1 Which dimensions are versioned

- **Type 2:** Dim_Product, Dim_Customer, Dim_Store. These are the three dimensions built from source attributes that can change.
- **Type 1:** Dim_Date. It is a generated calendar: no attribute in it comes from a source, so there is nothing in it to version.

### 8.2 Columns added by the Type 2 build

| Column | Type | Nullable | Meaning |
|---|---|---|---|
| version_number | int | no | 1 for the first version of a business key. The Unknown member is 0. |
| valid_from | date | no | First day the version applies, inclusive. |
| valid_to | date | yes | First day the version no longer applies, exclusive. Null on the current version. |
| is_current | boolean | no | True on exactly one row per business key. |
| row_hash | string, 64 hex characters | no | Hash of the tracked attributes. The merge compares hashes, not a hand-written rule per column. Nulls are folded to a token before hashing. |
| version_key | bigint | no | xxhash64 of the business key and the version number. -1 on the Unknown member. |

The tracked attributes are `category` and the four physical attributes for Dim_Product, the city, state and zip prefix for Dim_Customer, and the store city, state and zip prefix for Dim_Store. The entity keys (`product_key`, `customer_key`, `store_key`) are unchanged, so every existing join still works.

### 8.3 Unknown member

Unchanged in meaning and never versioned: one row per dimension with entity key -1, business key `UNKNOWN`, `version_number` 0, `valid_from` 1900-01-01, `valid_to` null and `is_current` true. Version 0 keeps it distinct from every real version, which start at 1.

### 8.4 Where it runs, and what it does not do

Notebook 09 reads Silver for one batch and Gold `fact_sales`, read only, and writes only under `06-tmp/scd2/`. It is not part of the pipeline and it writes nothing to `03-curated/`.

`fact_sales` needs no change: it keeps the entity keys, so it joins to the current version through `is_current = true`. Known limitation: attributing a sale to the version that was current on the order date needs a date-range join on the order date, which the fact build does not do. It is recorded as not done rather than approximated.

### 8.5 Run evidence (2026-12-08)

Run on the Spark pool `sparkretail` against Silver batch `2026-01-01`, sections 5 to 7 of the notebook. Nothing was written outside `06-tmp/scd2/`.

- Version 1 reproduced the production counts exactly, Unknown row included: `dim_product` 32,952 rows, `dim_customer` 96,097, `dim_store` 3,096.
- The merge created 8 versions from the 9-row change table: 5 product, 3 customer, 0 store. After it `dim_product` holds 32,957 rows with 32,952 current, `dim_customer` 96,100 with 96,097 current, and `dim_store` 3,096 with 3,096 current.
- Each dimension has exactly one current row per business key, each expired version ends on the day the version that follows it starts, and the Unknown row stays a single current row at version 0. The control product, listed in the change table with the values it already had, was not versioned.
- Product `bb50f2e236e5eea0100680137654686c` shows both versions: `health_beauty` from 2026-01-01 to 2026-01-02, not current, and `home_appliances` from 2026-01-02, current.
- The fact total is 13,496,408.43 under the version 1 join and under the current-version join. The five changed products carry 63,885.00, 54,730.20, 48,899.34, 46,916.51 and 42,938.66 in sales, and those sales sit under the category of the version that is joined.

The run stopped three times, each time on the notebook's own assertion: the Unknown member was missing because an empty frame was unioned in, then the merge read and overwrote the same path in one plan, then the changed keys were counted after the overwrite. ADR 0012 records the three fixes under Implementation notes.

## 9. Streaming ingestion (2026-12-08)

The streaming demo (`notebooks/10_streaming_ingestion.ipynb`, ADR 0013, `docs/streaming.md`) does not change the star schema, the dimensions, the fact table or the Type 2 design in section 8. What it adds is a way to ingest order items as they arrive.

- The streamed event is one order item: its business key and its two amounts. `sales_key` is `xxhash64(order_id, order_item_id)`, the same expression `04_silver_to_gold.ipynb` uses for the fact, so a streamed row and a fact row carry the same key for the same item.
- The demo writes its output under `06-tmp/stream/orders_items`, not into `03-curated/`. It is not a new Gold table and it is not part of the model.
- Nothing in Gold changes if streaming is adopted later: a stream would write Silver partitions as micro-batches arrive, and the same batch build would produce the same five Gold tables. The audit zone would gain one row per micro-batch instead of one per run.
- What would change is the fact: it is a snapshot of one batch. A stream that keeps appending would need either a scheduled Gold rebuild per batch or a streaming sink that upserts on the fact grain (`sales_key`). That is a separate decision with its own record.

Run evidence, 2026-12-08: 2,000 order items arrived in two files, the checkpoint carried the batch sequence across a restart (batch 0 with 1,000 rows, batch 1 with 1,000 rows, batch 2 with 0 rows), 2,000 rows were written with 0 duplicated business keys, and the money written, 243,217.90, equals the money staged.
