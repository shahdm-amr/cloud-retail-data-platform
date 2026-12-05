"""Consistency checks between the schema documents of the repository.

Run from the repository root:

    python -m pytest tests -q

These tests do not open Spark and do not read the lake. They check that the
recorded schema agrees with itself: `docs/data/source_schema.md`, the profiling
report, the ingestion log and the expected counts in the pipeline
documentation. A failure means one document drifted from the recorded run,
which is what this file is for.

The Spark checks that read the real files stay in `notebooks/03_data_quality.ipynb`.
`tests/README.md` explains why they are not duplicated here.
"""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCE_SCHEMA = ROOT / "docs" / "data" / "source_schema.md"
PROFILING = ROOT / "docs" / "data" / "data_profiling_report.md"
PIPELINE_DOC = ROOT / "pipelines" / "pipeline_documentation.md"
INGESTION_LOG = (
    ROOT / "pipelines" / "ingestion" / "ingestion_log_20261129T130437Z.json"
)


def _number(text):
    """Turn '1,000,163' into 1000163."""
    return int(text.replace(",", "").strip())


def _sections(path):
    """Split a markdown file into {level-2 heading: [lines]}."""
    sections = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def _table_rows(lines):
    """Return the cells of every markdown table row, header and separator skipped."""
    rows = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not cells or set("".join(cells)) <= set("-: "):
            continue
        rows.append(cells)
    return rows[1:]


def source_schema():
    """{file name: [(column, source type), ...]} from docs/data/source_schema.md."""
    schema = {}
    for name, lines in _sections(SOURCE_SCHEMA).items():
        schema[name] = [(row[0], row[1]) for row in _table_rows(lines)]
    return schema


def profiling():
    """{file name: rows, columns, duplicate_rows, column list} from the profile."""
    profile = {}
    for name, lines in _sections(PROFILING).items():
        text = "\n".join(lines)
        counts = re.search(r"Rows:\s*([\d,]+)\s*\|\s*Columns:\s*(\d+)", text)
        duplicates = re.search(r"Duplicate rows:\s*([\d,]+)", text)
        assert counts and duplicates, f"profiling report has no counts for {name}"
        profile[name] = {
            "rows": _number(counts.group(1)),
            "columns": int(counts.group(2)),
            "duplicate_rows": _number(duplicates.group(1)),
            "column_rows": [(row[0], row[1]) for row in _table_rows(lines)],
        }
    return profile


def pipeline_expected_counts():
    """{file name: expected rows} from section 4 of the pipeline documentation."""
    lines = _sections(PIPELINE_DOC)["4. Files and expected row counts"]
    counts = {}
    for cells in _table_rows(lines):
        if cells[0].endswith(".csv"):
            counts[cells[0]] = _number(cells[1])
    return counts


def ingestion_log():
    """{file name: record} from the committed ingestion log."""
    records = json.loads(INGESTION_LOG.read_text(encoding="utf-8"))
    return {record["file"]: record for record in records}


@pytest.mark.parametrize(
    "document", ["source_schema", "profiling", "pipeline_expected_counts"]
)
def test_every_document_covers_the_same_nine_files(document):
    reader = {
        "source_schema": source_schema,
        "profiling": profiling,
        "pipeline_expected_counts": pipeline_expected_counts,
    }[document]
    assert set(reader()) == set(ingestion_log())


@pytest.mark.parametrize("name", sorted(ingestion_log()))
def test_columns_match_between_the_schema_and_the_profile(name):
    assert profiling()[name]["column_rows"] == source_schema()[name]


@pytest.mark.parametrize("name", sorted(ingestion_log()))
def test_profiled_column_count_matches_the_column_table(name):
    profile = profiling()[name]
    assert profile["columns"] == len(profile["column_rows"])


@pytest.mark.parametrize("name", sorted(ingestion_log()))
def test_row_counts_agree_across_the_documents(name):
    record = ingestion_log()[name]
    assert profiling()[name]["rows"] == record["expected_rows"]
    assert record["actual_rows"] == record["expected_rows"]
    assert pipeline_expected_counts()[name] == record["expected_rows"]


def test_every_ingestion_check_succeeded():
    failed = {
        name: record["status"]
        for name, record in ingestion_log().items()
        if record["status"] != "SUCCESS"
    }
    assert failed == {}


def test_no_column_name_repeats_within_a_file():
    for name, columns in source_schema().items():
        names = [column for column, _ in columns]
        assert len(names) == len(set(names)), name
