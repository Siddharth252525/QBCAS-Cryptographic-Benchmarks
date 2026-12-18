import csv
import json
import math
import statistics as st
from pathlib import Path
from collections import Counter, defaultdict

profiles = {
    "low": Path("profiles/low/results"),
    "medium": Path("profiles/medium/results"),
    "laptop": Path("results")
}

output = Path("results/comparative")
output.mkdir(parents=True, exist_ok=True)

all_raw = []
all_summary = []
reference = json.loads(Path("config.json").read_text())

parameter_keys = [
    "n", "m", "p", "sigma", "beta_sig",
    "hash_algorithm", "hash_input_encoding",
    "hash_input_bytes", "gaussian_convention",
    "gaussian_precision_bits", "benchmark_workers",
    "warmup_iterations", "measured_iterations"
]

operations = {
    "hash_digest", "random_element",
    "matrix_generation", "uniform_vector",
    "discrete_gaussian_vector",
    "matrix_vector_product",
    "transposed_matrix_vector_product",
    "inner_product", "norm_verification"
}

for profile, directory in profiles.items():
    runs = sorted(directory.glob("final_*"))
    assert len(runs) == 3, (profile, len(runs))

    grouped = defaultdict(list)

    for run_id, run in enumerate(runs, 1):
        cfg = json.loads(
            (run / "config.json").read_text()
        )

        for key in parameter_keys:
            assert cfg[key] == reference[key], key

        with (run / "raw_results.csv").open() as f:
            rows = list(csv.DictReader(f))

        assert len(rows) == 540

        counts = Counter(
            (r["operation"], r["phase"])
            for r in rows
        )

        assert set(r["operation"] for r in rows) == operations
        assert set(r["phase"] for r in rows) == {
            "warmup", "measured"
        }

        for op in operations:
            assert counts[(op, "warmup")] == 10
            assert counts[(op, "measured")] == 50

            for phase in ["warmup", "measured"]:
                ids = [
                    r["iteration"] for r in rows
                    if r["operation"] == op
                    and r["phase"] == phase
                ]
                assert len(ids) == len(set(ids))

        for r in rows:
            ns = int(r["elapsed_ns"])
            assert ns > 0

            all_raw.append({
                "profile": profile,
                "run_id": run_id,
                "source_directory": str(run),
                **r
            })

            if r["phase"] == "measured":
                grouped[r["operation"]].append(
                    ns / 1_000_000
                )

        print(profile, run.name, "PASS")

    with (
        directory / "combined/summary_results.csv"
    ).open() as f:
        previous = {
            r["operation"]: r
            for r in csv.DictReader(f)
        }

    for op, values in grouped.items():
        assert len(values) == 150

        q1, _, q3 = st.quantiles(
            values, n=4, method="inclusive"
        )

        row = {
            "profile": profile,
            "operation": op,
            "runs": 3,
            "iterations": len(values),
            "mean_ms": st.mean(values),
            "std_ms": st.stdev(values),
            "median_ms": st.median(values),
            "q1_ms": q1,
            "q3_ms": q3,
            "min_ms": min(values),
            "max_ms": max(values)
        }

        for key in [
            "mean_ms", "std_ms", "median_ms",
            "q1_ms", "q3_ms", "min_ms", "max_ms"
        ]:
            assert math.isclose(
                row[key], float(previous[op][key]),
                rel_tol=1e-9, abs_tol=1e-9
            ), (profile, op, key)

        all_summary.append(row)

assert len(all_raw) == 4860
assert len(all_summary) == 27

measured = sum(
    r["phase"] == "measured" for r in all_raw
)
assert measured == 4050

for filename, rows in [
    ("master_raw_results.csv", all_raw),
    ("master_summary_results.csv", all_summary)
]:
    with (output / filename).open("w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=list(rows[0]),
            lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)

print("\nALL NINE RUNS VERIFIED")
print("Measured executions:", measured)
print("Warmup executions:", len(all_raw)-measured)
print("Total raw records:", len(all_raw))
print("Summary rows:", len(all_summary))
print("Results:", output)
