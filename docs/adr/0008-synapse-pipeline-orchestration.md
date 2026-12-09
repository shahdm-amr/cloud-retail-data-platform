# ADR 0008: Synapse pipeline for end-to-end orchestration

Date: 2026-12-04
Status: Implemented

## Context

Running the notebooks by hand means starting eight notebooks in the right order and waiting between them. That is error-prone and slow to repeat, and it makes a full re-run hard to demonstrate. The project brief asks for monitored pipeline execution.

## Decision

One Synapse pipeline, `pl_retail_end_to_end` in workspace `synapse-retail-mwd`, runs the stages in order with On-success links: `00_validate_ingestion`, `02_bronze_to_silver`, `03_data_quality`, `04_silver_to_gold`, `05_gold_reconciliation_tests`, `06_business_insights`, `07_pipeline_health`. It is triggered by hand; there is no schedule. A failed activity stops the chain and marks the run Failed.

Notebook 01 stays out of the pipeline on purpose: its Part 2 is local pandas code, marked "Not for running on Synapse", and a pipeline runs the whole notebook. Its profiling output for this batch already exists in `05-audit` from the manual full run, so the health check is unaffected.

Notebooks 02 and 03 are the only activities with a parameters cell (`ENTITY = orders`, `BATCH_DATE = 2026-01-01`); the other notebooks use their built-in defaults, which point at the same batch.

## Consequences

- A full run is one click and about 14.5 minutes. First successful run: 2026-12-04, run `04a10cef`, all 7 activities Succeeded.
- No schedule means no surprise runs and no recurring cost: the pipeline object costs nothing, and a run only pays for Spark session time on `sparkretail`, which auto-pauses after 5 idle minutes (ADR 0006).
- Re-running is safe: writes replace only the `batch_date` partition, and Gold is overwritten with deterministic keys (ADR 0003).
- Runs are watched in the Monitor hub under Pipeline runs; notebook 07 prints the per-entity health view at the end.



## Amendment 2026-12-08: ingestion activity added

An ingest notebook, `notebooks/11_ingest_from_source.ipynb`, is added as the first activity of the pipeline, before `00_validate_ingestion`. It downloads the 9 Olist files from Kaggle with `kagglehub` and copies them unchanged to `01-raw/<group>/`, recording row count, size and SHA-256 per file in `05-audit/ingestion/`. This replaces the manual upload, so the pipeline now runs 8 activities and starts from the Kaggle source.

- Parameters: `BATCH_DATE = 2026-01-01` and `PIPELINE_RUN_ID = @pipeline().RunId`.
- The decision on scheduling does not change: the pipeline is still triggered by hand, because the dataset is static and a schedule would only cost Spark time.
- If the download fails (no internet access or a Kaggle token problem), the chain stops at the first activity. Files already in `01-raw` from the manual upload are not used in that case.
- The run time and activity count in "Consequences" describe run `04a10cef` (7 activities) and are kept as recorded. The first run with the ingest activity, `70707f3c-88a2-458d-a17e-a338f84256ed` on 2026-12-08, failed in that activity; the cause and the fix are in the amendment of 2026-12-09. The first successful run with the ingest activity is `0304779c-5e77-41a7-9fad-390c36178ad0`, 2026-12-09, all 8 activities Succeeded.



## Amendment 2026-12-09: kagglehub installed at pool level

The first run with the ingest activity, `70707f3c-88a2-458d-a17e-a338f84256ed` on 2026-12-08, failed in that activity after 3m49s with `errorCode 6002`, `MagicUsageError: %pip magic command is disabled`, `failureType UserError`, target `11 ingest from source`. The chain stopped there, so no other activity ran and nothing was written.

Cause: `%pip` and `%conda` are disabled inside a pipeline run by design. Microsoft's package documentation states that in-line commands like `%pip` and `%conda` are disabled in a pipeline run, and that installing the library to the Spark pool is recommended for the pipeline runs.

Decision: `kagglehub` is installed on the pool instead of from the notebook.

- A `requirements.txt` containing `kagglehub` is uploaded to the `sparkretail` pool in Synapse Studio under Manage > Apache Spark pools > sparkretail > Packages, and saved. Saving starts the system job `SystemReservedJob-LibraryManagement`; when it completes, new sessions use the updated pool libraries, and the pool restarts for the change to take effect.
- In `notebooks/11_ingest_from_source.ipynb` the `%pip install kagglehub` cell is replaced by a comment and `import kagglehub`. Nothing else in the notebook changed.
- The notebook no longer installs its own dependency, so any other pool that runs it needs the same package. The requirement is recorded here and in `pipelines/pipeline_documentation.md`, section 12.
- Microsoft's documentation states that installing from public repositories is not supported in a workspace with data exfiltration protection enabled; there the package has to be uploaded as a workspace library and attached to the pool. The install from PyPI completed in this workspace, so that restriction did not apply here.
- Run `0304779c-5e77-41a7-9fad-390c36178ad0` on 2026-12-09 is the first successful run with the ingest activity: all 8 activities Succeeded, 16m29s from the start of the ingest activity to the end of the last one.

## Evidence

- `pipelines/pipeline_documentation.md`, section 12 (activities, parameters, Spark settings, run history).
- `docs/monitoring.md`, section 8.
- `docs/run_results/pipeline_run_monitor.png`: Monitor view of run `04a10cef`, all 7 activities Succeeded.
- `docs/run_results/pipeline_run_ingest_20261209.png`: Monitor view of run `0304779c`, all 8 activities Succeeded, with the start time and duration of each activity.
- The failed run `70707f3c` is recorded in the Monitor activity run output of `11 ingest from source` (`errorCode 6002`, `MagicUsageError: %pip magic command is disabled`) and in `docs/run_results/README.md`.
