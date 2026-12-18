import csv
from pathlib import Path
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
COMBINED = RESULTS / "combined"
OUTPUT = RESULTS / "figures"

OUTPUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "legend.fontsize": 9,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.spines.top": False,
    "axes.spines.right": False
})

labels = {
    "hash_digest": "Hash digest",
    "random_element": "Random element",
    "matrix_generation": "Matrix generation",
    "uniform_vector": "Uniform vector",
    "discrete_gaussian_vector": "Gaussian vector",
    "matrix_vector_product": "Matrix-vector",
    "transposed_matrix_vector_product": "Transposed product",
    "inner_product": "Inner product",
    "norm_verification": "Norm verification"
}

def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def save_figure(fig, name):
    for extension in ["pdf", "svg", "png"]:
        path = OUTPUT / f"{name}.{extension}"

        fig.savefig(
            path,
            dpi=600,
            bbox_inches="tight"
        )

        print("Generated:", path.name)

    plt.close(fig)

summary = read_csv(
    COMBINED / "summary_results.csv"
)

operations = [
    row["operation"] for row in summary
]

names = [labels[op] for op in operations]

means = np.array([
    float(row["mean_ms"]) for row in summary
])

medians = np.array([
    float(row["median_ms"]) for row in summary
])

q1 = np.array([
    float(row["q1_ms"]) for row in summary
])

q3 = np.array([
    float(row["q3_ms"]) for row in summary
])

y = np.arange(len(operations))

# Figure 1: Combined primitive costs

fig, ax = plt.subplots(figsize=(8, 5))

ax.scatter(
    means, y,
    marker="s",
    color="#24558A",
    s=38,
    label="Mean",
    zorder=3
)

ax.errorbar(
    medians,
    y,
    xerr=[medians-q1, q3-medians],
    fmt="o",
    color="#B85C38",
    capsize=3,
    label="Median and IQR",
    zorder=4
)

ax.set_yticks(y)
ax.set_yticklabels(names)
ax.invert_yaxis()
ax.set_xscale("log")

ax.set_xlabel("Execution time (ms)")
ax.set_title("Measured cryptographic primitive costs")

ax.grid(
    axis="x",
    which="both",
    linestyle=":",
    alpha=0.35
)

ax.legend(loc="lower right")

fig.tight_layout()

save_figure(fig, "figure3b_primitive_costs")

# Figure 2: Run-to-run comparison

folders = sorted(RESULTS.glob("final_*"))

assert len(folders) == 3

fig, ax = plt.subplots(figsize=(11, 5.5))

x = np.arange(len(operations))
width = 0.24

colors = ["#24558A", "#B85C38", "#508568"]

for i, folder in enumerate(folders):

    data = {
        row["operation"]: float(row["mean_ms"])
        for row in read_csv(
            folder / "summary_results.csv"
        )
    }

    values = [data[op] for op in operations]

    ax.bar(
        x + (i-1)*width,
        np.array(values) - 0.0001,
        width,
        label=f"Run {i+1}",
        color=colors[i],
        bottom=0.0001
    )

ax.set_yscale("log")
ax.set_ylim(bottom=0.0001)

ax.set_xticks(x)
ax.set_xticklabels(
    names,
    rotation=35,
    ha="right"
)

ax.set_ylabel("Mean execution time (ms)")
ax.set_title("Run-to-run timing comparison")

ax.grid(
    axis="y",
    which="both",
    linestyle=":",
    alpha=0.35
)

ax.legend()

fig.tight_layout()

save_figure(fig, "reproducibility_comparison")

# Figure 3: Complete timing distributions

raw = read_csv(
    COMBINED / "raw_results.csv"
)

groups = defaultdict(list)

for row in raw:

    if row["phase"] == "measured":
        groups[row["operation"]].append(
            int(row["elapsed_ns"]) / 1e6
        )

assert all(
    len(groups[op]) == 150
    for op in operations
)

fig, ax = plt.subplots(figsize=(11, 5.5))

ax.boxplot(
    [groups[op] for op in operations],
    labels=names,
    showfliers=True,
    showmeans=True,
    patch_artist=True,
    boxprops={
        "facecolor": "#DCE8F4",
        "edgecolor": "#24558A"
    },
    medianprops={
        "color": "#B85C38",
        "linewidth": 1.5
    },
    flierprops={
        "marker": "o",
        "markersize": 3,
        "alpha": 0.5
    }
)

ax.set_yscale("log")

plt.setp(
    ax.get_xticklabels(),
    rotation=35,
    ha="right"
)

ax.set_ylabel("Execution time (ms)")
ax.set_title("Timing distributions: 150 observations per primitive")

ax.grid(
    axis="y",
    which="both",
    linestyle=":",
    alpha=0.35
)

fig.tight_layout()

save_figure(fig, "timing_distributions")

print("\nALL THREE FIGURES GENERATED")
