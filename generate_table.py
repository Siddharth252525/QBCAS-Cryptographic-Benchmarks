import csv
from pathlib import Path

folder = Path("results/combined")

names = {
    "hash_digest": "Hash digest",
    "random_element": "Random element generation",
    "matrix_generation": "Full-rank matrix generation",
    "uniform_vector": "Uniform vector generation",
    "discrete_gaussian_vector": "Discrete Gaussian sampling",
    "matrix_vector_product": "Matrix-vector product",
    "transposed_matrix_vector_product": "Transposed matrix-vector product",
    "inner_product": "Inner product",
    "norm_verification": "Norm verification"
}

with open(folder / "summary_results.csv") as f:
    rows = list(csv.DictReader(f))

lines = [
    r"\begin{table*}[t]",
    r"\centering",
    r"\caption{Measured primitive-level execution costs on a virtualized laptop using an independent experimental parameter configuration.}",
    r"\label{tab:primitive_benchmarks}",
    r"\begin{tabular}{lrrrr}",
    r"\hline",
    r"Cryptographic primitive & Samples & Mean (ms) & SD (ms) & Median (ms) \\",
    r"\hline"
]

for row in rows:
    lines.append(
        f"{names[row['operation']]} & "
        f"{row['iterations']} & "
        f"{float(row['mean_ms']):.6f} & "
        f"{float(row['std_ms']):.6f} & "
        f"{float(row['median_ms']):.6f} "
        + r"\\"
    )

lines.extend([
    r"\hline",
    r"\end{tabular}",
    r"\end{table*}"
])

path = folder / "figure3b_table.tex"

path.write_text(
    "\n".join(lines) + "\n"
)

print(path.read_text())
print("LATEX TABLE GENERATED:", path)
