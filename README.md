# QBCAS Cryptographic Benchmarks

## Overview

This repository provides an independent and
reproducible implementation of nine cryptographic
primitives relevant to lattice-based certificateless
aggregate signature research.

All execution times were measured on a laptop
running a virtualized Ubuntu environment.

No simulated hardware timings, timing multipliers,
or estimated device-specific results are included.

## Experimental Dataset

| Metric | Value |
|---|---:|
| Cryptographic primitives | 9 |
| Correctness tests passed | 14 |
| Full benchmark runs | 3 |
| Warm-ups per primitive per run | 10 |
| Measurements per primitive per run | 50 |
| Combined measurements per primitive | 150 |
| Total measured executions | 1350 |
| Total warm-up executions | 270 |
| Total final raw records | 1620 |
| Pilot measurements | 27 |
| Discarded observations | 0 |

Pilot observations are excluded from the combined
statistics.

## Hardware and Software

- Intel Core Ultra 7 155H
- Four allocated virtual CPUs
- 7.57 GiB guest RAM
- Ubuntu 24.04.3 LTS
- Python 3.12.3
- Single-worker execution
- time.perf_counter_ns timing

## Experimental Parameters

| Parameter | Value |
|---|---|
| Matrix rows | 128 |
| Matrix columns | 256 |
| Prime modulus | 2^160 - 47 |
| Gaussian sigma | 3.2 |
| Gaussian convention | Standard |
| Experimental norm threshold | 64 |
| Hash algorithm | SHA-512 |
| Hash input size | 256 bytes |
| Gaussian CDT precision | 128 bits |
| Gaussian support radius | 48 |

## Implemented Primitives

1. SHA-512 digest computation
2. Uniform random field element generation
3. Full-row-rank random matrix generation
4. Uniform random vector generation
5. Discrete Gaussian vector sampling
6. Modular matrix-vector multiplication
7. Modular transposed matrix-vector multiplication
8. Modular inner product
9. Centered Euclidean norm verification

## Installation

Create an isolated Python environment:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

## Correctness Tests

    python -m unittest discover -s tests -v

## Configuration Validation

    python benchmark.py --validate-only

## Pilot Benchmark

    python benchmark.py --config config_pilot.json --pilot

## Full Benchmark

    python benchmark.py

Each execution creates a separate timestamped
results directory.

## Verify Latest Full Run

    python verify_results.py

## Aggregate Published Results

    python aggregate_results.py

The aggregation script expects exactly three full
benchmark directories with identical configurations.

Use a separate working copy for new experiments
to avoid mixing them with the published dataset.

## Generate Tables and Figures

    python generate_table.py
    python generate_figures.py

## Results

- results/combined/raw_results.csv
- results/combined/summary_results.csv
- results/combined/aggregation_metadata.json
- results/combined/figure3b_table.tex
- results/figures/

Individual benchmark directories retain raw
measurements, environment metadata, configuration
and Gaussian sampler metadata.

## Primitive Execution Costs

![Primitive execution costs](results/figures/figure3b_primitive_costs.png)

## Reproducibility Comparison

![Reproducibility comparison](results/figures/reproducibility_comparison.png)

## Timing Distributions

![Timing distributions](results/figures/timing_distributions.png)

## Methodology and Limitations

See documentation/experimental_methodology.md.

The original simulation implementation and exact
parameters were unavailable.

These experiments use independently selected
workload parameters. They are not an exact
reproduction of the original simulation.

The parameter set has not been validated for
SIS/ISIS security.

The experimental norm threshold is not a derived
signature acceptance bound.

The Gaussian sampler is finite-precision,
truncated and not constant-time.

These benchmarks do not establish end-to-end
protocol performance or post-quantum security.

## Citation

A permanent archival DOI will be added after
the repository release is published.

## Ubuntu System Package Installation

The published measurements were obtained using
Ubuntu system Python packages.

On Ubuntu 24.04, the following installation
method can be used:

    sudo apt update
    sudo apt install python3-pycryptodome python3-psutil python3-sympy python3-mpmath python3-matplotlib python3-numpy

Run the scripts using python3.

The requirements.txt file records the original
library versions. Exact installation through pip
may require compatible package builds.

Actual timings depend on hardware, operating
system, virtualization and system workload.

---

## Extended three-profile resource evaluation

The original laptop benchmark has been extended
with two resource-constrained Docker profiles.

| Profile | CPU | RAM | Measurements |
|---|---|---|---:|
| Low-resource Docker | 0.5 vCPU quota | 512 MiB | 1350 |
| Medium-resource Docker | 1 vCPU quota | 2 GiB | 1350 |
| Laptop VM baseline | 4 visible vCPUs | 7.57 GiB | 1350 |
| Total | | | 4050 |

The extended dataset contains 4,860 final raw
records, including 810 warm-up executions.

All nine final runs passed comparative data
verification. No outliers were removed.

### Comparative results

- [Master raw dataset](results/comparative/master_raw_results.csv)
- [Master statistical summary](results/comparative/master_summary_results.csv)
- [Figure 3(b) LaTeX table](results/comparative/figure3b_comparative_table.tex)
- [Experimental methodology](documentation/resource_profile_evaluation.md)

### Figure 3(b): Mean execution costs

![Mean comparison](results/comparative/figures/figure3b_comparative_mean.png)

### Median and interquartile range

![Median comparison](results/comparative/figures/comparative_median_iqr.png)

### Execution-time distributions

![Timing distributions](results/comparative/figures/comparative_timing_distributions.png)

### Reproduction

Build the dedicated benchmark image:

    docker build -t qbcas-benchmark:1.0 -f docker/Dockerfile .

Run a resource-profile benchmark in a separate
working copy to preserve the archived results:

    bash docker/run_profile.sh low final
    bash docker/run_profile.sh medium final

Each command performs one final run. Three runs per
profile are required for the comparative analysis.

Regenerate the comparative artifacts from archived data:

    python3 compare_profiles.py
    python3 generate_comparative_figures.py
    python3 generate_comparative_table.py

All three profiles share the same physical laptop.
These are measured resource-profile comparisons,
not independent Raspberry Pi, HPC or desktop
hardware measurements.
