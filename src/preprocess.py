"""Inspect and clean Campus IT metrics using Python's standard library."""

import csv
import math
import sys
from collections import Counter
from pathlib import Path


# preprocess.py is in src/, so its parent directory is the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_PATH = PROJECT_ROOT / "data" / "raw" / "campus_it_metrics.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "campus_it_metrics_clean.csv"

REQUIRED_COLUMNS = (
    "timestamp",
    "active_users",
    "response_time_ms",
    "cpu_usage_pct",
    "memory_usage_pct",
    "db_query_time_ms",
    "network_latency_ms",
    "bandwidth_usage_pct",
    "error_count",
    "root_cause",
)
NUMERIC_COLUMNS = (
    "active_users",
    "response_time_ms",
    "cpu_usage_pct",
    "memory_usage_pct",
    "db_query_time_ms",
    "network_latency_ms",
    "bandwidth_usage_pct",
    "error_count",
)
PERCENTAGE_COLUMNS = {
    "cpu_usage_pct",
    "memory_usage_pct",
    "bandwidth_usage_pct",
}
INTEGER_COLUMNS = {"active_users", "error_count"}


def parse_valid_number(column: str, text: str) -> float | None:
    """Return a valid finite number, or None when the value is invalid."""
    try:
        value = float(text)
    except ValueError:
        return None

    if not math.isfinite(value) or value < 0:
        return None
    if column in PERCENTAGE_COLUMNS and value > 100:
        return None
    if column in INTEGER_COLUMNS and not value.is_integer():
        return None
    return value


def inspect_and_clean(input_path: Path, output_path: Path) -> None:
    """Report input data quality and save valid unique records to a new CSV."""
    print(f"Starting preprocessing: {input_path}", flush=True)

    if not input_path.is_file():
        raise FileNotFoundError(
            f"Input CSV was not found at:\n  {input_path}\n"
            "Generate data/raw/campus_it_metrics.csv before running preprocessing."
        )

    print("Reading and checking the input CSV...", flush=True)
    with input_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.reader(csv_file)
        try:
            column_names = [name.strip() for name in next(reader)]
        except StopIteration as error:
            raise ValueError(f"The input CSV is empty: {input_path}") from error

        if not column_names or any(not name for name in column_names):
            raise ValueError("The input CSV header contains an empty column name.")
        if len(column_names) != len(set(column_names)):
            raise ValueError("The input CSV contains duplicate column names.")

        missing_required_columns = set(REQUIRED_COLUMNS) - set(column_names)
        if missing_required_columns:
            raise ValueError(
                "The input CSV is missing required columns: "
                + ", ".join(sorted(missing_required_columns))
            )

        total_records = 0
        malformed_rows = 0
        duplicate_count = 0
        invalid_numeric_counts = {column: 0 for column in NUMERIC_COLUMNS}
        missing_counts = {column: 0 for column in column_names}
        numeric_values = {column: [] for column in NUMERIC_COLUMNS}
        category_counts = Counter()
        cleaned_records = []
        seen_rows = set()

        for raw_values in reader:
            total_records += 1
            if len(raw_values) != len(column_names):
                malformed_rows += 1
                continue

            row = {
                column: value.strip()
                for column, value in zip(column_names, raw_values)
            }

            for column, value in row.items():
                if not value:
                    missing_counts[column] += 1

            if row["root_cause"]:
                category_counts[row["root_cause"]] += 1

            row_is_valid = all(row[column] for column in column_names)
            for column in NUMERIC_COLUMNS:
                number = parse_valid_number(column, row[column])
                if number is None:
                    invalid_numeric_counts[column] += 1
                    row_is_valid = False
                else:
                    numeric_values[column].append(number)

            row_key = tuple(row[column] for column in column_names)
            if row_key in seen_rows:
                duplicate_count += 1
                continue
            seen_rows.add(row_key)

            if row_is_valid:
                cleaned_records.append(row)

    print(f"Records found (excluding header): {total_records}", flush=True)
    print(f"Column names ({len(column_names)}): {', '.join(column_names)}")
    print("Missing values by column:")
    for column in column_names:
        print(f"  {column}: {missing_counts[column]}")

    print(f"Duplicate rows (extra copies): {duplicate_count}")
    print(f"Rows with an unexpected number of fields: {malformed_rows}")
    print("Invalid numeric values by column:")
    for column in NUMERIC_COLUMNS:
        print(f"  {column}: {invalid_numeric_counts[column]}")

    print("Numeric minimum and maximum (valid numeric values):")
    for column in NUMERIC_COLUMNS:
        values = numeric_values[column]
        if values:
            print(f"  {column}: min={min(values):g}, max={max(values):g}")
        else:
            print(f"  {column}: no valid values")

    print("Root-cause category counts (input records):")
    for category, count in sorted(category_counts.items()):
        print(f"  {category}: {count}")

    print(f"Saving cleaned data to: {output_path}", flush=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=column_names)
        writer.writeheader()
        writer.writerows(cleaned_records)

    print(f"Cleaned records saved: {len(cleaned_records)}")
    print(f"Preprocessing complete. Original CSV was not modified.")


def main() -> int:
    """Run preprocessing and display actionable errors if it cannot complete."""
    print("Campus IT dataset preprocessing started.", flush=True)
    try:
        inspect_and_clean(INPUT_PATH, OUTPUT_PATH)
    except (OSError, ValueError) as error:
        print(f"Preprocessing failed: {error}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
