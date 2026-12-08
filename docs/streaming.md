# Streaming Ingestion

Scope: what the streaming demo does, what its checkpoint proves, and what a real deployment would take. The demo is `notebooks/10_streaming_ingestion.ipynb`; it reads Silver `sales/order_items`, writes only under `06-tmp/stream/`, and ran on 2026-12-08 (section 7). Nothing in the pipeline and nothing in Gold changed.

Batch: `batch_date = 2026-01-01`.

## 1. What runs today

The pipeline is batch from end to end. Notebook 00 validates the nine CSV files, 02 and 03 build Silver and its checks, 04 builds Gold, and the Synapse pipeline `pl_retail_end_to_end` runs them in order when a batch is triggered by hand. Nothing ingests continuously, and no query runs between batches.

## 2. What the demo does

| Path (under `06-tmp/stream/`) | What it holds | Written by |
|---|---|---|
| `landing` | The folder the stream watches: one JSON file per arrival, 1,000 order items each | The notebook, sections 5 and 6 |
| `checkpoint` | What the stream has already consumed: the files it has processed and the batch counter | Spark, on every micro-batch |
| `orders_items` | The stream's output table, Parquet, one row per order item plus `sales_key` and the two amounts as `decimal(12,2)` | The stream |
| `batches` | One row per micro-batch: the run, the batch id and the rows read | The notebook, section 7 |

The query reads the landing folder with a declared schema, takes one file per micro-batch (`maxFilesPerTrigger` 1), and runs with `availableNow`, so each start consumes what is in the folder and stops. The checkpoint is what makes a restart safe: it records which files have been consumed, so a query started again on the same checkpoint reads only what arrived since.

The 2,000 events are real Silver order items, taken in a fixed order and split into two files, so the same rows are streamed on every run. The notebook stages both files itself because there is no upstream system here; section 3 of the notebook says what a landing zone would be instead.

## 3. What the checkpoint proves (2026-12-08)

| Start | What was in the folder | Micro-batch | Rows read |
|---|---|---|---|
| First | File 1 | 0 | 1,000 |
| After file 2 | Files 1 and 2 | 1 | 1,000 |
| With nothing new | Files 1 and 2 | 2 | 0 |

The second start did not read file 1 again, and it continued the batch sequence at 1 rather than starting at 0. The third start read nothing at all. After all three, the output table held 2,000 rows, the same 2,000 business keys with 0 written twice, and 243,217.90 in sales against 243,217.90 staged.

## 4. What a real deployment would take

- A landing zone fed by an upstream process: an export from the source system, a copy activity in ADF or Synapse, or a folder a vendor drops into. The staging cells in the notebook would go.
- A continuous trigger (`processingTime`) or a scheduled job, rather than `availableNow`.
- Auto Loader (`cloudFiles`) once the volume grows, for file notifications and schema evolution.
- A sink that matches the requirement: Parquet with an append if the stream only adds rows, or a Delta table with `foreachBatch` and a `MERGE` on the business key if it has to upsert.
- The checkpoint kept in durable storage and never deleted between runs, and the query watched like any other job: an alert if it stops, and a record of the last batch id and its row count.
- The Silver contract unchanged: the stream would write the same `02-processed/` partitions the batch load writes, so everything downstream keeps working.

## 5. Limits

- Not proved: a failure in the middle of a batch, schema drift in the arriving files, late or out-of-order files, and two writers on one checkpoint. Each needs its own test before anyone relies on the stream for real data.
- Scale: 2,000 rows and one file per micro-batch. Nothing here exercises a large arrival or a long-running query.
- Re-runs: section 5 of the notebook deletes the four demo folders, so the notebook gives the same numbers every time it is run from the top. A single streaming cell re-run on its own will read nothing, because the checkpoint has moved on.
- The demo is not in the pipeline and writes nothing outside `06-tmp/stream/`.

## 6. Cost

One short Spark session on `sparkretail`, which pauses after 5 idle minutes. No new Azure resource, no Event Hubs namespace, no additional storage account. See `docs/cost_report.md`.

## 7. Run record, 2026-12-08

`notebooks/10_streaming_ingestion.ipynb` ran on the Spark pool `sparkretail` against Silver batch `2026-01-01` and passed every assertion on the first attempt: `order_items` 112,650, 2,000 events selected, two files of 1,000 rows with no shared business key, batches 0, 1 and 2 with 1,000, 1,000 and 0 rows, 2,000 rows written, 0 duplicated business keys, and 243,217.90 written against 243,217.90 staged. The design is in ADR 0013, the run record in `docs/run_results/README.md`, and what streaming does not change about the model in `docs/dimensional_model_documentation.md`, section 9.
