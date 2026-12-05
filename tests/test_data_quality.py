"""Consistency checks over the recorded data quality results.

Run from the repository root:

    python -m pytest tests -q

These tests do not open Spark and do not read the lake. They check that the
numbers recorded in `docs/run_results/README.md` and `README.md` agree with each
other and with the ingestion log: the reconciliation rule holds per entity, the
total equals the sum of the entities, the one warning matches the warning
section, the pending entities stay out of the summary, and the Gold arithmetic
in the README matches the recorded Silver and Gold counts.

The Spark checks that produce these numbers stay in notebooks 03 and 05.
`tests/README.md` explains why they are not duplicated here.
"""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RUN_RESULTS = ROOT / "docs" / "run_results" / "README.md"
README = ROOT / "README.md"
INGESTION_LOG = (
    ROOT / "pipelines" / "ingestion" / "ingestion_log_20261129T130437Z.json"
)

# The entity names in the summary table are the Silver entity names. The source
# file names are the ones in the ingestion log. The mapping is written out
# because the last pair differs by more than a prefix.
ENTITY_TO_FILE = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "product_category_translation": "product_category_name_translation.csv",
}

SUMMARY_HEADING = "02 and 03 - All Active Entities (summary)"
WARNING_HEADING = "Warning"
PENDING_HEADING = "Pending entities"


def _number(text):
    """Turn '1,000,163' into 1000163."""
    return int(text.replace(",", "").replace("*", "").strip())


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


def _section_lines(path, heading):
    return "\n".join(_sections(path)[heading])


def _subsection(path, heading):
    """Lines under a level-3 heading, up to the next heading of any level."""
    collected = []
    inside = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            if inside:
                break
            inside = line.startswith("### ") and line.strip("# ").strip() == heading
            continue
        if inside:
            collected.append(line)
    assert collected, f"no subsection named {heading}"
    return "\n".join(collected)


def _summary_rows():
    """Return the summary table as (entities, total) with numbers and verdicts."""
    entities = {}
    total = None
    lines = _sections(RUN_RESULTS)[SUMMARY_HEADING]
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.replace("**", "").strip() for cell in stripped.strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        if not re.fullmatch(r"[\d,]+", cells[1]):
            continue  # header row
        name = cells[0].replace("*", "")
        row = {
            "input": _number(cells[1]),
            "valid": _number(cells[2]),
            "rejected": _number(cells[3]),
            "verdict": cells[4],
        }
        if name.lower() == "total":
            total = row
        elif name != "Entity":
            entities[name] = row
    assert entities, "the summary table has no entity rows"
    assert total is not None, "the summary table has no total row"
    return entities, total


def ingestion_log():
    records = json.loads(INGESTION_LOG.read_text(encoding="utf-8"))
    return {record["file"]: record for record in records}


def test_every_entity_reconciles_input_valid_and_rejected():
    entities, _ = _summary_rows()
    for name, row in entities.items():
        assert row["input"] == row["valid"] + row["rejected"], name


def test_the_total_row_equals_the_sum_of_the_entities():
    entities, total = _summary_rows()
    for column in ("input", "valid", "rejected"):
        assert total[column] == sum(row[column] for row in entities.values()), column


def test_no_entity_failed():
    entities, total = _summary_rows()
    for name, row in entities.items():
        assert row["verdict"].startswith("PASS"), name
    assert "FAIL" not in total["verdict"]


def test_the_warning_in_the_table_matches_the_warning_section():
    entities, _ = _summary_rows()
    warned = {name for name, row in entities.items() if "WARN" in row["verdict"]}
    assert warned == {"order_payments"}
    warning = _subsection(RUN_RESULTS, WARNING_HEADING)
    assert "order_payments" in warning
    assert re.search(r"9 rows have `payment_value = 0`", warning)


def test_input_counts_match_the_ingestion_log():
    entities, _ = _summary_rows()
    records = ingestion_log()
    assert set(entities) == set(ENTITY_TO_FILE)
    for name, row in entities.items():
        record = records[ENTITY_TO_FILE[name]]
        assert row["input"] == record["expected_rows"] == record["actual_rows"], name


def test_the_pending_entities_are_outside_the_summary():
    entities, _ = _summary_rows()
    pending = _subsection(RUN_RESULTS, PENDING_HEADING)
    counts = {
        "geolocation": 1_000_163,
        "order_reviews": 99_224,
    }
    for name, count in counts.items():
        assert name not in entities
        assert re.search(rf"{name}`? \({count:,} rows\)", pending), name
    records = ingestion_log()
    assert records["olist_geolocation_dataset.csv"]["expected_rows"] == 1_000_163
    assert records["olist_order_reviews_dataset.csv"]["expected_rows"] == 99_224


def test_the_gold_arithmetic_in_the_readme_holds():
    text = README.read_text(encoding="utf-8")
    fact_sales = re.search(r"`fact_sales`\s+([\d,]+)\s+rows", text)
    silver_items = re.search(r"Silver has ([\d,]+) items in total", text)
    canceled = re.search(r"the ([\d,]+) items of canceled orders", text)
    assert fact_sales and silver_items and canceled, "README gold paragraph changed"
    assert (
        _number(silver_items.group(1)) - _number(canceled.group(1))
        == _number(fact_sales.group(1))
    )


def test_the_gold_count_matches_the_run_results():
    section = _section_lines(RUN_RESULTS, "04 - Silver to Gold")
    fact_sales = re.search(r"`fact_sales` has ([\d,]+) rows", section)
    assert fact_sales, "section 04 no longer states the fact_sales row count"
    readme_fact_sales = re.search(
        r"`fact_sales`\s+([\d,]+)\s+rows", README.read_text(encoding="utf-8")
    )
    assert _number(fact_sales.group(1)) == _number(readme_fact_sales.group(1))
