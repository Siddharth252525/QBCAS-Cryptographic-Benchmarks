import csv
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("results/comparative")
OUT = ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

with (ROOT / "master_summary_results.csv").open() as f:
    summary = {
        (r["profile"], r["operation"]): r
        for r in csv.DictReader(f)
    }

with (ROOT / "master_raw_results.csv").open() as f:
    raw = [
        r for r in csv.DictReader(f)
        if r["phase"] == "measured"
    ]

operations = [
    "hash_digest",
    "random_element",
    "matrix_generation",
    "uniform_vector",
    "discrete_gaussian_vector",
    "matrix_vector_product",
    "transposed_matrix_vector_product",
    "inner_product",
    "norm_verification"
]

labels = [
    "Hash",
    "Random element",
    "Matrix generation",
    "Uniform vector",
    "Discrete Gaussian",
    "Matrix-vector product",
    "Transposed product",
    "Inner product",
    "Norm verification"
]

profiles = ["low", "medium", "laptop"]

names = [
    "Low-resource Docker",
    "Medium-resource Docker",
    "Laptop VM baseline"
]

colors = ["#D55E00", "#0072B2", "#009E73"]
markers = ["o", "s", "^"]

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 11,
    "legend.fontsize": 9,
    "pdf.fonttype": 42
})

def save(fig, name):
    for ext in ["pdf", "svg", "png"]:
        fig.savefig(
            OUT / f"{name}.{ext}",
            dpi=600,
            bbox_inches="tight"
        )
    plt.close(fig)
    print(name, "GENERATED")

# Figure 1: Mean execution cost
fig, ax = plt.subplots(figsize=(10, 6))
y = np.arange(len(operations))

for i, profile in enumerate(profiles):
    means = [
        float(summary[profile, op]["mean_ms"])
        for op in operations
    ]

    ax.scatter(
        means, y + (i-1)*0.23,
        color=colors[i],
        marker=markers[i],
        s=45,
        label=names[i]
    )

ax.set_xscale("log")
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlabel("Mean execution time (ms)")
ax.grid(axis="x", which="both", alpha=0.25)
ax.legend(loc="lower right")
fig.tight_layout()
save(fig, "figure3b_comparative_mean")

# Figure 2: Median and interquartile range
fig, ax = plt.subplots(figsize=(10, 6))

for i, profile in enumerate(profiles):
    med = np.array([
        float(summary[profile, op]["median_ms"])
        for op in operations
    ])

    q1 = np.array([
        float(summary[profile, op]["q1_ms"])
        for op in operations
    ])

    q3 = np.array([
        float(summary[profile, op]["q3_ms"])
        for op in operations
    ])

    ax.errorbar(
        med,
        y + (i-1)*0.23,
        xerr=[med-q1, q3-med],
        fmt=markers[i],
        color=colors[i],
        capsize=3,
        label=names[i]
    )

ax.set_xscale("log")
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlabel("Median execution time (ms), with IQR")
ax.grid(axis="x", which="both", alpha=0.25)
ax.legend(loc="lower right")
fig.tight_layout()
save(fig, "comparative_median_iqr")

# Figure 3: Complete timing distributions
fig, ax = plt.subplots(figsize=(14, 7))

for i, profile in enumerate(profiles):
    values = [
        [
            int(r["elapsed_ns"]) / 1_000_000
            for r in raw
            if r["profile"] == profile
            and r["operation"] == op
        ]
        for op in operations
    ]

    assert all(len(v) == 150 for v in values)

    bp = ax.boxplot(
        values,
        positions=y + (i-1)*0.24,
        widths=0.20,
        patch_artist=True,
        showfliers=True,
        showmeans=True,
        manage_ticks=False,
        flierprops={
            "markersize": 2,
            "alpha": 0.5
        }
    )

    for box in bp["boxes"]:
        box.set_facecolor(colors[i])
        box.set_alpha(0.65)

    ax.plot([], [], color=colors[i],
            linewidth=6, label=names[i])

ax.set_yscale("log")
ax.set_xticks(y)
ax.set_xticklabels(labels, rotation=30, ha="right")
ax.set_ylabel("Execution time (ms)")
ax.grid(axis="y", which="both", alpha=0.25)
ax.legend()
fig.tight_layout()
save(fig, "comparative_timing_distributions")

print("\nALL COMPARATIVE FIGURES GENERATED")
