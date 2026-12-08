# ADR 0012: Slowly changing dimensions type 2 on an isolated path, production Gold stays type 1

Date: 2026-12-08
Status: Implemented

## Context

Every dimension in `03-curated/` is SCD Type 1, overwrite (decision 6 in
`docs/dimensional_model_documentation.md`): a changed product or customer replaces its row and
the earlier values are lost. Slowly changing dimensions are one of the additions the
supervising engineer asked for beyond the medallion build.

Three facts shape the decision. The lake holds one Silver batch (`2026-01-01`) and the source is
a fixed set of nine CSV files, so there is no second extract to version. The Gold numbers are
verified and reconciled (`fact_sales` 112,108 rows, revenue 13,496,408.43), and Power BI and the
reconciliation notebook read them today. A change to the production build would put those
numbers at risk for the sake of a demonstration.

## Decision

- Type 2 for the three dimensions built from source attributes: Dim_Product, Dim_Customer,
  Dim_Store. Dim_Date stays Type 1: it is a generated calendar, no attribute in it comes from a
  source, so there is nothing in it that can change.
- Six columns added: `version_number`, `valid_from`, `valid_to`, `is_current`, `row_hash` and
  `version_key`. The entity keys and every existing column stay as they are.
- `valid_from` is inclusive and `valid_to` is exclusive, and `valid_to` is null on the current
  version, so the versions of one business key tile without a gap or an overlap.
- The Unknown member is one row per dimension with `version_number` 0, effective from
  1900-01-01 and never expired, so it can never be mistaken for a real first version and never
  takes part in the merge.
- The demonstration runs on an isolated path. `notebooks/09_scd_type2_dimensions.ipynb` writes
  only under `06-tmp/scd2/`, the pattern ADR 0009 used for Delta, and the production dimensions
  in `03-curated/` stay Type 1.
- The second version comes from a documented change table of real business keys from the same
  batch, because there is no second extract to version. The notebook states how the rows are
  chosen, and includes a control row whose values do not change.
- `fact_sales` is not changed. It keeps the entity keys, so it joins to the current version
  through `is_current = true`, or to a specific version through `version_key`.

## Implementation notes (2026-12-08)

The run stopped three times before every assertion passed, once per defect below. Each stop was
caught by the notebook's own check rather than by inspection, and each produced a rule the code
now follows.

- **The Unknown member is built from a one-row frame.** The first version appended the Unknown
  row by unioning an empty frame that carried the dimension's schema, which adds no rows. Version
  1 came out at 32,951 product rows against 32,952 expected, and the count assertion stopped the
  run at the first dimension; the same helper builds all three. The row is now built from a
  one-row frame cast to the dimension's own column types.
- **A merge that reads a path and rewrites it is materialized first.** The first merge attempt
  stopped with `SparkFileNotFoundException`: the overwrite deleted the directory that the same
  plan still had to scan. The merged frame is now cached and counted before the write.
- **A value computed from the frame that reads the target is counted before the overwrite.**
  Counting the changed keys after the write re-read the merged table, where those keys are no
  longer current, and returned 0 against an expected 5. The count is taken before the write, and
  every check after it reads the written table rather than the plan that produced it.

## Consequences

- Version 1 reproduces the production counts exactly, Unknown row included: 32,952 product,
  96,097 customer, 3,096 store. The versioning columns add nothing to the model that is already
  published, which is what makes the design a candidate for the production build later.
- The merge created 8 versions from the 9-row change table: 5 product, 3 customer, 0 store.
  After it, `dim_product` holds 32,957 rows with 32,952 current, `dim_customer` 96,100 with
  96,097 current, and `dim_store` 3,096 with 3,096 current.
- Each dimension keeps exactly one current row per business key, every expired version ends on
  the day the next version starts, the Unknown row stays a single current row at version 0, and
  the control product, listed in the change table with the values it already had, was not
  versioned.
- The fact total stays at 13,496,408.43 under the version 1 join and under the current-version
  join, while the sales of the five changed products appear under the category of the version
  that is joined.
- It does not prove that a source has changed. The lake holds one batch and the change table is
  derived from it.
- Attributing a sale to the version that was current on the order date is not done. It needs a
  date-range join on the order date in the fact build, which would change the fact and the
  verified numbers, so it is recorded as a later step rather than approximated.
- **Boundary:** this is an isolated demonstration path. The production dimensions in
  `03-curated/` are still SCD Type 1 and nothing in the notebook writes there. Switching them to
  Type 2 changes dimension row counts that Power BI and `05_gold_reconciliation_tests.ipynb`
  read today, so it is a team decision with its own record, not a consequence of this one.
- Cost: one short Spark session on `sparkretail`, no new Azure resource.

## Evidence

`notebooks/09_scd_type2_dimensions.ipynb`, run on 2026-12-08 on the Spark pool `sparkretail`
against Silver batch `2026-01-01`:

- Section 2: orders 99,441, products 32,951, category translation 73, customers 99,441, sellers
  3,095, `fact_sales` 112,108.
- Section 3: business rows 32,951 product, 96,096 customer, 3,095 store.
- Section 4: change table, 9 rows.
- Section 5: version 1 at 32,952, 96,097 and 3,096 rows.
- Section 6: 5, 3 and 0 keys changed; 32,957, 96,100 and 3,096 rows in total; 32,952, 96,097 and
  3,096 current.
- Section 7: product `bb50f2e236e5eea0100680137654686c` with version 1 `health_beauty` from
  2026-01-01 to 2026-01-02, not current, and version 2 `home_appliances` from 2026-01-02,
  current. The five changed products carry 63,885.00, 54,730.20, 48,899.34, 46,916.51 and
  42,938.66 in sales. The fact totals 13,496,408.43 against version 1 and against the current
  versions.
- `docs/dimensional_model_documentation.md`, section 8: the columns and the null semantics.
- `docs/run_results/README.md`: the run record.
