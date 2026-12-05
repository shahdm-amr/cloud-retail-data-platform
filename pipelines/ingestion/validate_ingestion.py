"""Validate raw Olist files in Bronze (ADLS Gen2) and write an ingestion log.

Local (original CSVs in one flat folder):
  python validate_ingestion.py --mode local --path data/raw --batch-date 2026-01-01

Cloud (01-raw/<group>/ on stretaildatalake01):
  Option A, SAS token:  $env:AZURE_SAS = "<token>"
  Option B, your Azure login (needs a Storage Blob Data Reader role): az login
  python validate_ingestion.py --mode cloud --batch-date 2026-01-01

Options:
  --log-dir DIR   write the ingestion log into DIR instead of this script's folder.
                  The tests use it so a test run never writes into the repository.

Exit codes: 0 every file matches its expected row count, 1 at least one file
failed or mismatched, 2 bad arguments.
"""
import argparse
import datetime as dt
import io
import json
import os

ACCOUNT, CONTAINER = "stretaildatalake01", "retail-data"

# file -> (group folder under 01-raw, expected rows)
FILES = {
    "olist_orders_dataset.csv":              ("sales",     99441),
    "olist_order_items_dataset.csv":         ("sales",     112650),
    "olist_order_payments_dataset.csv":      ("sales",     103886),
    "olist_products_dataset.csv":            ("products",  32951),
    "product_category_name_translation.csv": ("products",  71),
    "olist_customers_dataset.csv":           ("customers", 99441),
    "olist_sellers_dataset.csv":             ("stores",    3095),
    "olist_geolocation_dataset.csv":         ("pending",   1000163),
    "olist_order_reviews_dataset.csv":       ("pending",   99224),
}


def location(name, files=None):
    """Blob path of a file inside the container, 01-raw/<group>/<name>."""
    files = FILES if files is None else files
    group = files[name][0]
    return f"01-raw/{group}/{name}"


def build_parser():
    """Command line interface. Kept in one place so tests can call it."""
    parser = argparse.ArgumentParser(
        description="Validate the raw Olist files against their expected row "
                    "counts and write an ingestion log.")
    parser.add_argument("--mode", choices=["local", "cloud"], default="local")
    parser.add_argument("--path", help="local folder that holds the CSV files")
    parser.add_argument("--batch-date", required=True,
                        help="YYYY-MM-DD, must match BATCH_DATE in the Silver notebooks")
    parser.add_argument("--log-dir", default=None,
                        help="folder for the ingestion log; default is this script's folder")
    return parser


def parse_batch_date(value):
    """Raise ValueError if the batch date is not YYYY-MM-DD."""
    return dt.datetime.strptime(value, "%Y-%m-%d")


def local_reader(base_path):
    """Reader that loads one CSV per file name from a local folder."""
    import pandas as pd  # imported here so the module imports without pandas

    def read(name):
        return pd.read_csv(os.path.join(base_path, name))

    return read


def cloud_reader(container):
    """Reader that downloads one blob per file name from the container."""
    import pandas as pd

    def read(name):
        data = container.get_blob_client(location(name)).download_blob().readall()
        return pd.read_csv(io.BytesIO(data))

    return read


def cloud_container():
    """Container client using a SAS token when present, otherwise az login."""
    from azure.storage.blob import ContainerClient

    sas = os.environ.get("AZURE_SAS", "").lstrip("?")
    if sas:
        credential = sas
    else:
        from azure.identity import DefaultAzureCredential
        credential = DefaultAzureCredential()
    return ContainerClient(f"https://{ACCOUNT}.blob.core.windows.net", CONTAINER,
                           credential=credential)


def validate(reader, batch_date, mode="local", files=None, now=None):
    """Check every file once and return (log rows, run id).

    ``reader`` is any callable that takes a file name and returns something with
    a length, so the check can run against Azure, a local folder or a fake in
    the tests. A file that cannot be read is recorded, not raised: one missing
    file must not stop the other eight from being reported.
    """
    files = FILES if files is None else files
    now = now or dt.datetime.now(dt.timezone.utc)
    run_id = now.strftime("%Y%m%dT%H%M%SZ")
    log = []

    for name, (group, expected) in files.items():
        try:
            rows = len(reader(name))
            status = "SUCCESS" if rows == expected else "MISMATCH"
        except Exception as exc:
            rows, status = None, f"FAILED: {type(exc).__name__}"
        log.append({
            "run_id": run_id,
            "batch_date": batch_date,
            "file": name,
            "group": group,
            "location": location(name, files) if mode == "cloud" else "local",
            "source": "Kaggle - Olist Brazilian E-Commerce",
            "mode": mode,
            "expected_rows": expected,
            "actual_rows": rows,
            "status": status,
            "checked_at_utc": now.isoformat(),
        })
        print(f"{name:45} {group:10} {rows!s:>10}  {status}")

    return log, run_id


def write_log(log, run_id, log_dir=None):
    """Write the ingestion log as JSON and return its path."""
    out_dir = log_dir or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"ingestion_log_{run_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)
    return path


def main(argv=None):
    """Run the validation and return the exit code."""
    args = build_parser().parse_args(argv)

    try:
        parse_batch_date(args.batch_date)
    except ValueError:
        print(f"error: --batch-date must be YYYY-MM-DD, got {args.batch_date!r}")
        return 2

    if args.mode == "local":
        if not args.path:
            print("error: --mode local needs --path")
            return 2
        reader = local_reader(args.path)
    else:
        reader = cloud_reader(cloud_container())

    log, run_id = validate(reader, args.batch_date, mode=args.mode)
    print("log saved:", write_log(log, run_id, args.log_dir))
    failed = [row for row in log if row["status"] != "SUCCESS"]
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
