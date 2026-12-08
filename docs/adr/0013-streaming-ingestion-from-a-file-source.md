# ADR 0013: Streaming ingestion from a file source, isolated demo

Date: 2026-12-08
Status: Implemented

## Context

The pipeline is batch from end to end: notebook 00 validates the nine CSV files, 02 and 03 build
Silver and its checks, 04 builds Gold, and the Synapse pipeline runs them in order when a batch is
triggered by hand. Streaming ingestion is the last of the additions the supervising engineer asked
for beyond the medallion build.

Three constraints shape the decision. The budget is 20 USD a month with alerts, so a stream of its
own cannot mean Event Hubs or any other new Azure resource; it has to run on the Spark pool that
already exists. The lake holds one Silver batch and there is no upstream system here that drops
files into a folder, so nothing arrives on its own. And the demo has to be readable in a notebook
she runs cell by cell, which rules out leaving a query running in the background between cells.

## Decision

- Structured Streaming with a **file source** on the same lake, in `06-tmp/stream/landing`. The
  schema is declared, not inferred, so a malformed file fails loudly instead of changing the table.
- `maxFilesPerTrigger` is 1, so one arriving file is one micro-batch and the batch ids in the audit
  are readable.
- The **checkpoint** lives in `06-tmp/stream/checkpoint`. It is what records which files have been
  consumed, it survives a restart of the query, and it is never deleted between runs.
- The output is Parquet at `06-tmp/stream/orders_items`, and one row per micro-batch is written to
  `06-tmp/stream/batches`.
- The trigger is `availableNow`, so each start consumes what is in the folder and stops. That lets
  the notebook run the stream three times in one sitting and show what each run consumed, instead
  of leaving a query running.
- The events are 2,000 real Silver order items, taken in a fixed order and split into two files of
  1,000, so the same rows are streamed on every run. Each event carries the business key
  (`order_id`, `order_item_id`) and the two amounts, and `sales_key` is the same `xxhash64` of the
  business key that `fact_sales` uses.
- The notebook stages both files itself, because there is no upstream system here. A real
  deployment points the landing folder at the zone the upstream writes to and deletes that part of
  the notebook; section 3 of the notebook says so.
- Writes only under `06-tmp/stream/`. Nothing in `03-curated/`, no change to the pipeline, no new
  Azure resource.

## Implementation notes (2026-12-08)

This was the one item of the five that ran clean on the first attempt. The reason is worth
recording next to the three stops that notebook 09 took: the notebook's logic was run on a local
Spark session against a synthetic Silver frame, twice from the top, before it was handed over. That
run established three behaviours the notebook now relies on: query progress entries are dicts, so
`p["batchId"]` and `p["numInputRows"]` are read as keys; a restart on the same checkpoint continues
the batch sequence instead of starting at 0; and a start with nothing new produces a micro-batch
with 0 input rows, or no batch at all, which the assertion accepts either way. It also added a
guard that batch-reads the landing folder and asserts the rows are visible before each stream
start, so a listing delay fails on a clear assertion rather than as a silent 0-row batch.

## Consequences

- 2,000 order items were streamed in two arrivals of 1,000, written as 2,000 rows with 0 duplicated
  business keys and 2,000 distinct keys. The money written, 243,217.90, equals the money staged.
- The checkpoint did its job across a restart: the first start consumed batch 0 with 1,000 rows,
  the restart after the second file consumed batch 1 with 1,000 rows, and a third start with
  nothing new consumed batch 2 with 0 rows. Nothing was read twice and nothing was duplicated.
- The demo does not prove behaviour under a failure in the middle of a batch, schema drift in the
  arriving files, late or out-of-order files, or two writers on one checkpoint. Each of those is a
  property of a production stream and would need its own test.
- It is a demonstration, not production streaming. The pipeline and the Gold tables are unchanged
  and the notebook is not part of the pipeline. A real deployment needs a landing zone fed by an
  upstream process, a continuous or scheduled trigger, Auto Loader at larger volume, and a Delta
  sink with `foreachBatch` and a `MERGE` if the stream has to upsert rather than append.
- Cost: one short Spark session on `sparkretail`, no new Azure resource and no Event Hubs namespace.

## Evidence

`notebooks/10_streaming_ingestion.ipynb`, run on 2026-12-08 on the Spark pool `sparkretail` against
Silver batch `2026-01-01`:

- Section 2: `order_items` 112,650, 2,000 events selected.
- Section 3: file 1 1,000 rows, file 2 1,000 rows, 0 shared business keys.
- Section 5: batch 0 read 1,000 rows.
- Section 6: batch 1 read 1,000 rows after the restart, and batch 2 read 0 rows with nothing new.
- Section 7: 2,000 rows written against 2,000 staged, 0 business keys written twice, 2,000
  distinct keys, and 243,217.90 written against 243,217.90 staged.
- `docs/streaming.md`: the design, the limits and what a real deployment would take.
- `docs/dimensional_model_documentation.md`, section 9: what streaming does and does not change
  about the model.
- `docs/run_results/README.md`: the run record.
