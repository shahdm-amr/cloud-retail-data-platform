"""Tests for the ingestion validator.

Run from the repository root:

    python -m pytest tests -q

The tests never touch Azure and never read the real CSV files. They inject a
fake reader, so a full run takes well under a second and works offline.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
INGESTION_DIR = ROOT / "pipelines" / "ingestion"
sys.path.insert(0, str(INGESTION_DIR))

import validate_ingestion as vi  # noqa: E402


class FakeFrame:
    """Stand-in for a DataFrame: the validator only needs the row count."""

    def __init__(self, rows):
        self._rows = rows

    def __len__(self):
        return self._rows


SMALL_FILES = {"a.csv": ("sales", 3), "b.csv": ("pending", 5)}


def fake_reader(counts, missing=()):
    """Reader that returns fixed row counts, or raises for named files."""

    def read(name):
        if name in missing:
            raise FileNotFoundError(name)
        return FakeFrame(counts[name])

    return read


# --------------------------------------------------------------------- paths
def test_location_builds_group_path():
    assert vi.location("olist_orders_dataset.csv") == "01-raw/sales/olist_orders_dataset.csv"
    assert vi.location("olist_sellers_dataset.csv") == "01-raw/stores/olist_sellers_dataset.csv"
    assert vi.location("olist_geolocation_dataset.csv") == "01-raw/pending/olist_geolocation_dataset.csv"


def test_location_accepts_a_custom_file_table():
    files = {"x.csv": ("customers", 1)}
    assert vi.location("x.csv", files) == "01-raw/customers/x.csv"


def test_expected_file_table_covers_the_nine_source_files():
    assert len(vi.FILES) == 9
    assert vi.FILES["olist_orders_dataset.csv"] == ("sales", 99441)
    assert vi.FILES["olist_order_items_dataset.csv"] == ("sales", 112650)
    assert vi.FILES["olist_geolocation_dataset.csv"] == ("pending", 1000163)


# ------------------------------------------------------------------ validate
def test_matching_counts_are_success():
    log, _ = vi.validate(fake_reader({"a.csv": 3, "b.csv": 5}),
                         "2026-01-01", files=SMALL_FILES)
    assert [row["status"] for row in log] == ["SUCCESS", "SUCCESS"]
    assert [row["actual_rows"] for row in log] == [3, 5]


def test_row_count_mismatch_is_flagged():
    log, _ = vi.validate(fake_reader({"a.csv": 2, "b.csv": 5}),
                         "2026-01-01", files=SMALL_FILES)
    assert log[0]["status"] == "MISMATCH"
    assert log[0]["actual_rows"] == 2
    assert log[0]["expected_rows"] == 3
    assert log[1]["status"] == "SUCCESS"


def test_unreadable_file_is_recorded_not_raised():
    log, _ = vi.validate(fake_reader({"a.csv": 3}, missing={"b.csv"}),
                         "2026-01-01", files=SMALL_FILES)
    assert log[1]["status"] == "FAILED: FileNotFoundError"
    assert log[1]["actual_rows"] is None
    # one broken file must not stop the others from being reported
    assert log[0]["status"] == "SUCCESS"


def test_log_rows_carry_the_audit_fields():
    log, run_id = vi.validate(fake_reader({"a.csv": 3, "b.csv": 5}),
                              "2026-01-01", files=SMALL_FILES)
    required = {"run_id", "batch_date", "file", "group", "location", "source",
                "mode", "expected_rows", "actual_rows", "status", "checked_at_utc"}
    assert required == set(log[0])
    assert all(row["run_id"] == run_id for row in log)
    assert log[0]["batch_date"] == "2026-01-01"
    assert log[0]["mode"] == "local"
    assert log[0]["location"] == "local"


def test_cloud_mode_records_the_blob_path():
    log, _ = vi.validate(fake_reader({"a.csv": 3, "b.csv": 5}),
                         "2026-01-01", mode="cloud", files=SMALL_FILES)
    assert log[0]["location"] == "01-raw/sales/a.csv"
    assert log[1]["location"] == "01-raw/pending/b.csv"


def test_run_id_is_derived_from_the_clock():
    import datetime as dt

    fixed = dt.datetime(2026, 1, 1, 12, 30, 45, tzinfo=dt.timezone.utc)
    _, run_id = vi.validate(fake_reader({"a.csv": 3, "b.csv": 5}), "2026-01-01",
                            files=SMALL_FILES, now=fixed)
    assert run_id == "20260101T123045Z"


# ----------------------------------------------------------------- log output
def test_log_is_written_as_valid_json(tmp_path):
    log, run_id = vi.validate(fake_reader({"a.csv": 3, "b.csv": 5}),
                              "2026-01-01", files=SMALL_FILES)
    path = Path(vi.write_log(log, run_id, log_dir=str(tmp_path)))
    assert path.name == f"ingestion_log_{run_id}.json"
    assert json.loads(path.read_text(encoding="utf-8")) == log


# ------------------------------------------------------------------ main()
def test_main_rejects_a_bad_batch_date():
    assert vi.main(["--mode", "local", "--path", "x", "--batch-date", "2026-13-01"]) == 2


def test_main_requires_a_path_in_local_mode():
    assert vi.main(["--mode", "local", "--batch-date", "2026-01-01"]) == 2


def test_main_returns_one_when_files_are_missing(tmp_path):
    code = vi.main(["--mode", "local", "--path", str(tmp_path),
                    "--batch-date", "2026-01-01", "--log-dir", str(tmp_path)])
    assert code == 1
    logs = list(tmp_path.glob("ingestion_log_*.json"))
    assert len(logs) == 1
    rows = json.loads(logs[0].read_text(encoding="utf-8"))
    assert len(rows) == 9
    assert all(row["status"].startswith("FAILED") for row in rows)


# ---------------------------------------------------------------- the script
def test_script_runs_from_the_command_line(tmp_path):
    """The CI job runs the file as a script, so the guard must work."""
    result = subprocess.run(
        [sys.executable, str(INGESTION_DIR / "validate_ingestion.py"),
         "--mode", "local", "--path", str(tmp_path),
         "--batch-date", "2026-01-01", "--log-dir", str(tmp_path)],
        capture_output=True, text=True, timeout=120)
    assert result.returncode == 1
    assert "olist_orders_dataset.csv" in result.stdout
    assert "log saved:" in result.stdout
    assert len(list(tmp_path.glob("ingestion_log_*.json"))) == 1


def test_script_rejects_a_bad_date_on_the_command_line(tmp_path):
    result = subprocess.run(
        [sys.executable, str(INGESTION_DIR / "validate_ingestion.py"),
         "--mode", "local", "--path", str(tmp_path),
         "--batch-date", "2026-13-01", "--log-dir", str(tmp_path)],
        capture_output=True, text=True, timeout=120)
    assert result.returncode == 2
    assert "YYYY-MM-DD" in result.stdout
