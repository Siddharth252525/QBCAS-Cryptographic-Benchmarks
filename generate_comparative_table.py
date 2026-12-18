import csv
from pathlib import Path

root = Path("results/comparative")

with (root / "master_summary_results.csv").open() as f:
    data = {
        (r["profile"], r["operation"]): r
        for r in csv.DictReader(f)
    }

operations = [
    ("hash_digest", "Hash computation"),
    ("random_element", "Random element"),
    ("matrix_generation", "Full-rank matrix generation"),
    ("uniform_vector", "Uniform random vector"),
    ("discrete_gaussian_vector", "Discrete Gaussian sampling"),
    ("matrix_vector_product", "Matrix-vector product"),
    ("transposed_matrix_vector_product", "Transposed matrix-vector product"),
    ("inner_product", "Inner product"),
    ("norm_verification", "Norm verification")
]

lines = [
    r"\begin{table*}[t]",
    r"\centering",
    r"\caption{Measured primitive execution costs across three resource profiles on the same physical laptop. Values are mean $\pm$ sample standard deviation in milliseconds, with 150 measurements per primitive per profile.}",
    r"\label{tab:comparative_primitive_costs}",
    r"\small",
    r"\begin{tabular}{lccc}",
    r"\hline",
    r"Primitive & Low-resource & Medium-resource & Laptop baseline \\",
    r"\hline"
]

for op, label in operations:
    cells = [label]

    for profile in ["low", "medium", "laptop"]:
        row = data[profile, op]
        mean = float(row["mean_ms"])
        sd = float(row["std_ms"])

        cells.append(
            f"${mean:.6f} \\pm {sd:.6f}$"
        )

    lines.append(" & ".join(cells) + r" \\")

lines.extend([
    r"\hline",
    r"\end{tabular}",
    r"\end{table*}"
])

path = root / "figure3b_comparative_table.tex"
path.write_text("\n".join(lines) + "\n")

print("LaTeX table generated:", path)
