# SQL Results - Serverless SQL layer (Member 6)

Database `retail_dw` on the Built-in serverless pool of `synapse-retail-mwd`.
Gold source: `03-curated/` (batch `2026-01-01`). Fill the **Actual** column from Synapse; evidence = screenshot name in `docs/run_results/`.

## 1. Validation script (`tests/sql_validation_checks.sql`)
| Check | Expected | Actual | Status | Screenshot |
|---|---|---|---|---|
| fact_sales rows | 112,108 | | | |
| sum(sales_amount) | 13,496,408.43 | | | |
| sum(freight_value) | 2,241,259.09 | | | |
| distinct orders | 98,205 | | | |
| FK orphans (4 dimensions) | 0 | | | |
| All other rows in the script | PASS | | | |

## 2. Analytical queries (`sql/06_analytical_queries.sql`) vs docs/insights.md
| Query | Expected (insights.md) | Actual | Match |
|---|---|---|---|
| Q1 top 10 products | 10 rows, revenue descending | | |
| Q2 monthly revenue | 24 months; 2017-11 = 1,003,862.14 | | |
| Q3 top stores (sellers) | #1 guariba SP 229,237.63 | | |
| Q4 yearly trend | 2016 = 46,733.75; 2017 = 6,108,492.27; 2018 = 7,341,182.41 | | |
| Q5 average order value | 137.43 (160.25 incl. freight) | | |
| Q6 categories | #1 health_beauty 1,255,695.13 (9.30 pct) | | |

## 3. Notes / issues found
-
