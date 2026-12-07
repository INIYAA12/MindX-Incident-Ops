"""Generate a reproducible synthetic campus IT monitoring dataset.

This data is for prototyping only; it does not represent real campus systems
or prove real-world model accuracy.
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


SEED = 42
RECORDS_PER_CATEGORY = 200
CATEGORIES = (
    "normal",
    "cpu_overload",
    "memory_pressure",
    "database_bottleneck",
    "network_congestion",
    "application_failure",
)
FIELDNAMES = (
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


def _bounded_gauss(
    rng: random.Random, mean: float, deviation: float, low: float, high: float
) -> float:
    return round(max(low, min(high, rng.gauss(mean, deviation))), 2)


def _make_record(rng: random.Random, root_cause: str, timestamp: datetime) -> dict:
    """Create one monitoring row with a distinguishable synthetic scenario."""
    active_users = rng.randint(40, 180)
    response_time = _bounded_gauss(rng, 180, 45, 70, 350)
    cpu = _bounded_gauss(rng, 35, 10, 5, 65)
    memory = _bounded_gauss(rng, 55, 10, 20, 78)
    db_query_time = _bounded_gauss(rng, 90, 25, 20, 180)
    network_latency = _bounded_gauss(rng, 30, 10, 5, 75)
    bandwidth = _bounded_gauss(rng, 40, 12, 5, 75)
    error_count = rng.randint(0, 3)

    if root_cause == "cpu_overload":
        active_users = rng.randint(180, 600)
        cpu = _bounded_gauss(rng, 91, 4, 80, 100)
        response_time = _bounded_gauss(rng, 900, 250, 450, 1800)
        error_count = rng.randint(1, 15)
    elif root_cause == "memory_pressure":
        active_users = rng.randint(150, 500)
        memory = _bounded_gauss(rng, 93, 3, 82, 100)
        response_time = _bounded_gauss(rng, 850, 220, 400, 1700)
        error_count = rng.randint(1, 12)
    elif root_cause == "database_bottleneck":
        db_query_time = _bounded_gauss(rng, 950, 220, 500, 1800)
        response_time = _bounded_gauss(rng, 1000, 250, 500, 1900)
        error_count = rng.randint(1, 10)
    elif root_cause == "network_congestion":
        network_latency = _bounded_gauss(rng, 420, 100, 220, 800)
        bandwidth = _bounded_gauss(rng, 94, 4, 82, 100)
        response_time = _bounded_gauss(rng, 950, 250, 450, 1800)
        error_count = rng.randint(1, 10)
    elif root_cause == "application_failure":
        response_time = _bounded_gauss(rng, 1200, 300, 500, 2200)
        error_count = rng.randint(20, 100)

    return {
        "timestamp": timestamp.isoformat(timespec="seconds"),
        "active_users": active_users,
        "response_time_ms": response_time,
        "cpu_usage_pct": cpu,
        "memory_usage_pct": memory,
        "db_query_time_ms": db_query_time,
        "network_latency_ms": network_latency,
        "bandwidth_usage_pct": bandwidth,
        "error_count": error_count,
        "root_cause": root_cause,
    }


def generate_data(output_path: Path | None = None) -> Path:
    """Write 1,200 balanced synthetic records and return the CSV path."""
    project_root = Path(__file__).resolve().parents[1]
    csv_path = output_path or project_root / "data" / "raw" / "campus_it_metrics.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    rng = random.Random(SEED)
    start_time = datetime(2025, 1, 1)
    rows = []
    for index in range(RECORDS_PER_CATEGORY * len(CATEGORIES)):
        category = CATEGORIES[index % len(CATEGORIES)]
        timestamp = start_time + timedelta(minutes=index)
        rows.append(_make_record(rng, category, timestamp))

    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    distribution = {category: 0 for category in CATEGORIES}
    for row in rows:
        distribution[row["root_cause"]] += 1

    print(f"Dataset saved to: {csv_path.resolve()}")
    print(f"Number of records: {len(rows)}")
    print("Category distribution:")
    for category, count in distribution.items():
        print(f"  {category}: {count}")

    return csv_path


if __name__ == "__main__":
    generate_data()
