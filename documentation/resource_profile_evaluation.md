# Resource-Constrained Cryptographic Primitive Evaluation

## Experimental platform

All experiments were performed on the same physical
laptop with an Intel Core Ultra 7 155H processor,
using a virtualized Ubuntu 24.04.3 LTS environment.

Three execution profiles were evaluated:

| Profile | CPU allocation | RAM | Environment |
|---|---|---|---|
| Low-resource | 0.5 vCPU quota | 512 MiB | Docker |
| Medium-resource | 1 vCPU quota | 2 GiB | Docker |
| Laptop baseline | 4 visible vCPUs | 7.57 GiB | Ubuntu VM |

The benchmark used one worker in all profiles.
Docker CPU and memory restrictions were verified
using Linux cgroup v2 interfaces.

Container swap was disabled for both Docker profiles.

## Software environment

- Python 3.12.3
- OpenSSL 3.0.13
- PyCryptodome 3.20.0
- psutil 5.9.8
- SymPy 1.12
- mpmath 1.2.1
- Docker 29.1.2

Reported software versions matched across profiles.
Identical binary builds were not independently verified.

## Experimental configuration

All profiles used identical cryptographic workload
parameters and primitive implementation source code.

- Matrix dimensions: 128 x 256
- Modulus: 160-bit prime
- Gaussian sigma: 3.2
- Experimental norm threshold: 64
- Hash algorithm: SHA-512
- Hash input: 256 raw bytes
- Gaussian CDT precision: 128 bits

These parameters define an independent experimental
workload and have not been security-validated.

## Measurement protocol

- Nine cryptographic primitives
- Three final runs per profile
- Ten warm-up executions per primitive per run
- Fifty measured executions per primitive per run
- 150 measured executions per primitive per profile
- 4,050 measured executions in total
- 810 warm-up executions
- 4,860 total final raw records

Execution time was recorded using perf_counter_ns().
Pilot measurements were excluded from final statistics.
No outliers were removed.

The two Docker profiles were executed sequentially
in alternating order, with 30-second intervals.
The laptop baseline was measured earlier.

Existing blockchain containers were temporarily
stopped during final benchmark execution.

## Statistical analysis

Mean, sample standard deviation, median, first and
third quartiles, minimum and maximum were calculated
from the individual measured execution times.

All nine final runs were checked for record counts,
parameter consistency, positive execution times,
unique iteration identifiers and agreement between
raw-data statistics and aggregated summaries.

## Main observations

Mean full-rank matrix generation times were:

- Low-resource: 2426.512597 ms
- Medium-resource: 1426.330431 ms
- Laptop baseline: 1027.582950 ms

The low-resource profile exhibited approximately
2.36 times the baseline mean matrix generation time.

The medium-resource profile exhibited approximately
1.39 times the baseline mean matrix generation time.

CPU throttling was observed in both Docker profiles.
No out-of-memory events were reported.

Several operations exhibited substantial timing
variability and non-monotonic performance ordering.
All observations were retained.

## Limitations

The three profiles share the same physical processor.
They are not three independent physical systems.

No Raspberry Pi, HPC or separate desktop hardware
was measured or emulated.

CPU quotas represent constrained scheduling capacity,
not different processor architectures or clock speeds.

Memory usage remained well below both container
memory limits. An independent memory-capacity effect
was therefore not established.

The earlier baseline measurement introduces possible
temporal and system-state differences.

The benchmark evaluates primitive-level execution
costs, not complete signature protocol latency.

The selected cryptographic parameters have not been
validated against SIS/ISIS security requirements.

The discrete Gaussian implementation is truncated,
finite-precision and not constant-time.

No hardware-specific timing extrapolation,
artificial scaling or fabricated measurements were used.

## Reproducibility artifacts

- docker/Dockerfile
- docker/run_profile.sh
- docker/image_metadata.json
- docker/package_versions.txt
- profiles/low/results/
- profiles/medium/results/
- results/comparative/master_raw_results.csv
- results/comparative/master_summary_results.csv
- results/comparative/figure3b_comparative_table.tex
- results/comparative/figures/
- compare_profiles.py
- generate_comparative_figures.py
- generate_comparative_table.py
