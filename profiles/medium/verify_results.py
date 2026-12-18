import csv
import json
import math
import statistics
from pathlib import Path
from collections import Counter

folder = sorted(Path("results").glob("final_*"))[-1]

with open(folder / "raw_results.csv") as f:
    rows = list(csv.DictReader(f))

with open(folder / "summary_results.csv") as f:
    summary = list(csv.DictReader(f))

with open(folder / "run_status.json") as f:
    status = json.load(f)

warmups = [r for r in rows if r["phase"] == "warmup"]
measured = [r for r in rows if r["phase"] == "measured"]

assert status["status"] == "completed"
assert status["mode"] == "final"
assert len(rows) == 540
assert len(warmups) == 90
assert len(measured) == 450
assert len(summary) == 9

assert all(int(r["elapsed_ns"]) > 0 for r in rows)

expected = {
    "hash_digest",
    "random_element",
    "matrix_generation",
    "uniform_vector",
    "discrete_gaussian_vector",
    "matrix_vector_product",
    "transposed_matrix_vector_product",
    "inner_product",
    "norm_verification"
}

assert set(r["operation"] for r in rows) == expected
assert set(s["operation"] for s in summary) == expected

assert Counter(r["operation"] for r in warmups) == {
    op: 10 for op in expected
}

assert Counter(r["operation"] for r in measured) == {
    op: 50 for op in expected
}

print("===== FINAL DATA VERIFICATION =====")

for s in summary:
    name = s["operation"]

    records = [
        r for r in measured
        if r["operation"] == name
    ]

    assert len(records) == 50
    assert len(set(r["iteration"] for r in records)) == 50

    values = [
        int(r["elapsed_ns"]) / 1e6
        for r in records
    ]

    calculated = {
        "mean_ms": statistics.mean(values),
        "std_ms": statistics.stdev(values),
        "median_ms": statistics.median(values),
        "min_ms": min(values),
        "max_ms": max(values)
    }

    for key, value in calculated.items():
        assert math.isclose(
            value,
            float(s[key]),
            rel_tol=1e-9,
            abs_tol=1e-9
        ), f"{name}: {key} mismatch"

    cv = (
        calculated["std_ms"] /
        calculated["mean_ms"] * 100
    )

    print(f"{name}: PASS | CV={cv:.2f}%")

print("\nTotal executions:", len(rows))
print("Warmup executions:", len(warmups))
print("Measured executions:", len(measured))
print("ALL FINAL DATA CHECKS PASSED")
