import csv
import json
import statistics
from pathlib import Path
from collections import defaultdict, Counter

ROOT = Path(__file__).resolve().parent

folders = sorted(
    (ROOT / "results").glob("final_*")
)

assert len(folders) == 3, "Expected three full runs"

output = ROOT / "results" / "combined"
output.mkdir(exist_ok=True)

all_rows = []
groups = defaultdict(list)
reference_config = None

for run_id, folder in enumerate(folders, 1):

    with open(folder / "run_status.json") as f:
        status = json.load(f)

    with open(folder / "config.json") as f:
        config = json.load(f)

    assert status["status"] == "completed"
    assert status["mode"] == "final"
    assert status["measured_executions"] == 450

    if reference_config is None:
        reference_config = config
    else:
        assert config == reference_config

    with open(folder / "raw_results.csv") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 540

    measured = [
        r for r in rows
        if r["phase"] == "measured"
    ]

    assert len(measured) == 450

    counts = Counter(
        r["operation"] for r in measured
    )

    assert len(counts) == 9
    assert all(v == 50 for v in counts.values())

    for row in rows:
        assert int(row["elapsed_ns"]) > 0

        all_rows.append({
            "run_id": run_id,
            "source_directory": folder.name,
            **row
        })

        if row["phase"] == "measured":
            groups[row["operation"]].append(
                int(row["elapsed_ns"]) / 1e6
            )

assert len(all_rows) == 1620
assert len(groups) == 9
assert sum(map(len, groups.values())) == 1350

with open(output / "raw_results.csv", "w") as f:
    writer = csv.DictWriter(
        f, fieldnames=list(all_rows[0])
    )
    writer.writeheader()
    writer.writerows(all_rows)

summary = []

for operation, values in groups.items():

    assert len(values) == 150

    mean = statistics.mean(values)
    sd = statistics.stdev(values)

    quartiles = statistics.quantiles(
        values, n=4, method="inclusive"
    )

    summary.append({
        "operation": operation,
        "runs": 3,
        "iterations": len(values),
        "mean_ms": mean,
        "std_ms": sd,
        "median_ms": statistics.median(values),
        "q1_ms": quartiles[0],
        "q3_ms": quartiles[2],
        "min_ms": min(values),
        "max_ms": max(values),
        "cv_percent": 100 * sd / mean
    })

with open(output / "summary_results.csv", "w") as f:
    writer = csv.DictWriter(
        f, fieldnames=list(summary[0])
    )
    writer.writeheader()
    writer.writerows(summary)

with open(output / "config.json", "w") as f:
    json.dump(reference_config, f, indent=4)

metadata = {
    "runs": 3,
    "operations": 9,
    "measurements_per_operation": 150,
    "total_measured_executions": 1350,
    "total_warmup_executions": 270,
    "total_raw_records": 1620,
    "pilot_included": False,
    "outliers_removed": False,
    "standard_deviation": "sample SD",
    "source_directories": [
        folder.name for folder in folders
    ]
}

with open(output / "aggregation_metadata.json", "w") as f:
    json.dump(metadata, f, indent=4)

print("===== COMBINED BENCHMARK RESULTS =====")

for row in summary:
    print(
        f"{row['operation']:36s} | "
        f"Mean={row['mean_ms']:12.6f} ms | "
        f"SD={row['std_ms']:12.6f} ms | "
        f"Median={row['median_ms']:12.6f} ms"
    )

print("\nTotal runs: 3")
print("Total measurements: 1350")
print("Total raw records: 1620")
print("Outliers removed: NONE")
print("Pilot included: NO")
print("AGGREGATION COMPLETED")
