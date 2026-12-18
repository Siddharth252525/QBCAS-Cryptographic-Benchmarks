# Experimental Methodology

## Platform

- Intel Core Ultra 7 155H laptop
- Ubuntu 24.04.3 LTS virtual machine
- Four allocated virtual CPUs
- Approximately 7.57 GiB guest RAM
- Python 3.12.3
- Single-worker execution
- High-resolution time.perf_counter_ns timer

## Experimental Parameters

- Matrix rows: n = 128
- Matrix columns: m = 256
- Prime modulus: p = 2^160 - 47
- Gaussian sigma: 3.2
- Gaussian convention: standard
- Experimental norm threshold: 64
- Hash function: SHA-512
- Hash input: 256 raw bytes
- Gaussian CDT precision: 128 bits
- Gaussian support: integers from -48 to 48

## Measurement Procedure

Nine cryptographic primitives were evaluated.

Three separate full benchmark runs were performed.
Each run included 10 warm-up executions and 50
measured executions per primitive.

Total measured executions: 1350.
Total warm-up executions: 270.
Total final raw records: 1620.

Pilot measurements were excluded from the final
statistical analysis.

No measured observations were discarded.

Arithmetic input preparation was excluded from
the corresponding arithmetic operation timings.

Matrix generation included random matrix sampling
and modular full-row-rank verification.

A pre-generated matrix was reused within each run
for matrix-vector multiplication benchmarks.

Gaussian CDT construction was measured separately
and excluded from vector sampling timings.

The combined statistics were calculated directly
from all 150 measured observations per primitive.

Standard deviation refers to sample standard
deviation.

## Limitations

The original simulation implementation and exact
parameter configuration were unavailable.

The present experiments therefore constitute an
independent primitive-level benchmark rather than
an exact reproduction of the original simulation.

The selected parameters are experimental workload
parameters and have not been validated as a secure
SIS/ISIS parameter set.

The norm threshold is an experimental threshold,
not a derived QBCAS signature acceptance bound.

The hash benchmark measures SHA-512 digest
computation, not complete hash-to-field or
hash-to-challenge mappings.

The Gaussian sampler uses a finite-precision,
truncated CDT implementation. It is not a
constant-time production cryptographic sampler.

Decimal rounding error has not been formally
bounded.

All measurements were collected on the same
virtualized laptop. No Raspberry Pi, HPC, or
separate desktop measurements were performed.

Timing variation may be influenced by virtualization,
host scheduling and processor frequency changes.
The exact causes were not established.

These experiments do not establish end-to-end
protocol performance or post-quantum security.
