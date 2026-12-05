# Tests

What lives in this folder, what the CI job runs, and where the other checks are.

## What CI runs

The files in `tests/` with pytest, one step in `.github/workflows/ci.yml` named
`Python tests (pytest)`:

```
python3 -m pip install --disable-pip-version-check --quiet pytest pandas
python3 -m pytest tests -q
```

The suite runs offline, reads no CSV files and nothing from the lake, needs no
Azure credentials, and takes under a second. The ingestion test injects a fake
reader. The two consistency tests read only the markdown and JSON already in the
repository.

## What is covered

| Area | What the test asserts |
| --- | --- |
| Blob paths | `location()` builds `01-raw/<group>/<file>` from the file table |
| File table | nine source files, and the expected counts for orders, order items and geolocation |
| Row counts | a match is `SUCCESS`, a different count is `MISMATCH` with both numbers kept |
| Unreadable file | recorded as `FAILED: <ExceptionName>`, and the other files are still checked |
| Log content | every audit field present, `run_id` derived from the clock, cloud mode records the blob path |
| Log output | valid JSON on disk, named `ingestion_log_<run_id>.json` |
| Exit codes | 0 all good, 1 any failure or mismatch, 2 bad arguments |
| Script guard | the file runs as a script and returns the same codes from the command line |
| Schema documents | `test_schema.py`: the nine source files, their columns and types, and their row counts agree across `docs/data/source_schema.md`, the profiling report, the ingestion log and the pipeline documentation |
| Quality results | `test_data_quality.py`: every entity reconciles input = valid + rejected, the total equals the sum of the entities, the one warning matches the warning section, the pending entities stay out of the summary, and the Gold arithmetic in `README.md` holds |

## What is not here, and why

These checks exist in the repository already, and they need the lake, so they
are not duplicated as pytest:

| Check | Where it lives | Why not here |
| --- | --- | --- |
| Silver schema, rules and quality results | `notebooks/03_data_quality.ipynb` | Runs on Synapse Spark against `02-processed`, needs the ADLS data |
| Gold reconciliation and integrity | `notebooks/05_gold_reconciliation_tests.ipynb` | Same: Spark and the Gold files, and it raises at the end so it is already a gate |
| Dashboard versus Gold, SQL checks | `powerbi/tests/test_sql_results.md` | Recorded results of five SQL checks in serverless SQL |

The two consistency files are not a re-run of those checks. They read the
markdown and JSON already in the repository and assert that the recorded numbers
agree with each other, so they stay offline and fail only when a document drifts
from the recorded run.

The CI job is deliberately read-only with no Azure credentials (ADR 0007). A
pytest file that needs credentials would fail on every pull request or would
have to be skipped, and a skipped test is a false signal. If the team later
wants those checks in CI, the honest route is a separate workflow with a service
principal, not a test that quietly skips.

## Running locally

```
python -m pytest tests -q
```

Needs `pytest` and `pandas` (`pip install pytest pandas`).

## Adding a test

Pure function or file-level check: add it here. Anything that needs the lake or
Spark: keep it in a notebook and add a row to the table above, so this file stays
the map of where every check lives.
