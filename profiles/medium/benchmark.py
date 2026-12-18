import argparse
import csv
import hashlib
import json
import platform
import secrets
import ssl
import statistics
import sys
import time

from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from decimal import Decimal

import psutil
import Cryptodome
import sympy
import mpmath

from Cryptodome.Util.number import isPrime

from src.hash_operations import hash_digest

from src.random_generation import (
    random_element,
    uniform_vector
)

from src.matrix_operations import (
    generate_matrix,
    matrix_vector_product,
    transposed_matrix_vector_product
)

from src.vector_operations import inner_product

from src.gaussian_sampler import DiscreteGaussianSampler

from src.norm_verification import norm_verification


ROOT = Path(__file__).resolve().parent


def load_config(path):

    with open(path) as f:
        cfg = json.load(f)

    required = [
        "n",
        "m",
        "p",
        "sigma",
        "beta_sig",
        "hash_algorithm",
        "hash_input_encoding",
        "hash_input_bytes",
        "gaussian_convention",
        "gaussian_precision_bits"
    ]

    missing = [
        k for k in required
        if cfg.get(k) is None
    ]

    if missing:
        raise ValueError(
            "Missing parameters: " + ", ".join(missing)
        )

    n = int(cfg["n"])
    m = int(cfg["m"])
    p = int(cfg["p"])

    if n != 128:
        raise ValueError("Expected n = 128")

    if m <= n:
        raise ValueError("Required m > n")

    if p.bit_length() != 160:
        raise ValueError("Expected a 160-bit modulus")

    if not isPrime(p, false_positive_prob=1e-12):
        raise ValueError("Modulus failed primality test")

    sigma = Decimal(str(cfg["sigma"]))

    if not sigma.is_finite() or sigma <= 0:
        raise ValueError("Invalid sigma")

    if Fraction(str(cfg["beta_sig"])) <= 0:
        raise ValueError("Invalid beta_sig")

    if int(cfg["hash_input_bytes"]) <= 0:
        raise ValueError("Invalid hash input length")

    if cfg["hash_input_encoding"] != "raw_bytes":
        raise ValueError(
            "Only raw_bytes currently implemented"
        )

    digest = hashlib.new(cfg["hash_algorithm"])

    if digest.digest_size != 64:
        raise ValueError("Expected 64-byte hash digest")

    if cfg["gaussian_convention"] not in (
        "standard", "lattice"
    ):
        raise ValueError("Invalid Gaussian convention")

    if int(cfg["gaussian_precision_bits"]) < 64:
        raise ValueError("Insufficient Gaussian precision")

    if cfg["warmup_iterations"] != 10:
        raise ValueError("Expected 10 warm-up iterations")

    if cfg["measured_iterations"] != 50:
        raise ValueError("Expected 50 measured iterations")

    if cfg["benchmark_workers"] != 1:
        raise ValueError("Expected single-worker execution")

    return cfg


def get_environment(cfg):

    cpu_model = "Unknown"

    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass

    return {
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "platform_label": cfg["platform_label"],
        "platform": platform.platform(),
        "os": platform.freedesktop_os_release(),
        "architecture": platform.machine(),
        "cpu_model": cpu_model,
        "logical_cpu_count": psutil.cpu_count(),
        "visible_physical_cpu_count": psutil.cpu_count(
            logical=False
        ),
        "ram_bytes": psutil.virtual_memory().total,
        "ram_available_bytes": psutil.virtual_memory().available,
        "swap_bytes": psutil.swap_memory().total,
        "python_version": sys.version,
        "openssl_version": ssl.OPENSSL_VERSION,
        "pycryptodome_version": Cryptodome.__version__,
        "sympy_version": sympy.__version__,
        "mpmath_version": mpmath.__version__,
        "psutil_version": psutil.__version__,
        "timer": "time.perf_counter_ns",
        "timer_resolution_seconds": time.get_clock_info(
            "perf_counter"
        ).resolution,
        "workers": 1,
        "virtualized_environment": True,
        "load_average": list(psutil.getloadavg())
    }


def write_json(path, data):

    with open(path, "w") as f:
        json.dump(data, f, indent=4)


def run_benchmark(cfg, output, pilot=False):

    n = int(cfg["n"])
    m = int(cfg["m"])
    p = int(cfg["p"])

    beta_sig = Fraction(str(cfg["beta_sig"]))

    algorithm = cfg["hash_algorithm"]
    input_bytes = int(cfg["hash_input_bytes"])

    warmups = 2 if pilot else 10
    iterations = 3 if pilot else 50

    output.mkdir(parents=True, exist_ok=False)

    write_json(output / "config.json", cfg)

    write_json(
        output / "environment.json",
        get_environment(cfg)
    )

    # Gaussian table setup measured separately.
    start = time.perf_counter_ns()

    sampler = DiscreteGaussianSampler(
        sigma=str(cfg["sigma"]),
        precision_bits=int(
            cfg["gaussian_precision_bits"]
        ),
        convention=cfg["gaussian_convention"]
    )

    setup_ns = time.perf_counter_ns() - start

    sampler_metadata = sampler.metadata()
    sampler_metadata["setup_time_ns"] = setup_ns

    write_json(
        output / "gaussian_metadata.json",
        sampler_metadata
    )

    # Prepare a valid matrix outside arithmetic timings.
    G = generate_matrix(n, m, p)

    operations = [
        (
            "hash_digest",
            hash_digest,
            lambda: (
                secrets.token_bytes(input_bytes),
                algorithm
            )
        ),
        (
            "random_element",
            random_element,
            lambda: (p,)
        ),
        (
            "matrix_generation",
            generate_matrix,
            lambda: (n, m, p)
        ),
        (
            "uniform_vector",
            uniform_vector,
            lambda: (m, p)
        ),
        (
            "discrete_gaussian_vector",
            sampler.sample_vector,
            lambda: (m,)
        ),
        (
            "matrix_vector_product",
            matrix_vector_product,
            lambda: (
                G, uniform_vector(m, p), p
            )
        ),
        (
            "transposed_matrix_vector_product",
            transposed_matrix_vector_product,
            lambda: (
                G, uniform_vector(n, p), p
            )
        ),
        (
            "inner_product",
            inner_product,
            lambda: (
                uniform_vector(m, p),
                uniform_vector(m, p),
                p
            )
        ),
        (
            "norm_verification",
            norm_verification,
            lambda: (
                sampler.sample_vector(m),
                p,
                beta_sig
            )
        )
    ]

    summary = []

    raw_fields = [
        "operation",
        "phase",
        "iteration",
        "elapsed_ns",
        "elapsed_ms"
    ]

    with open(
        output / "raw_results.csv",
        "w",
        newline=""
    ) as raw_file:

        writer = csv.DictWriter(
            raw_file,
            fieldnames=raw_fields
        )

        writer.writeheader()

        for name, function, prepare in operations:

            timings = []

            print(
                f"\nRunning: {name}",
                flush=True
            )

            for phase, count in [
                ("warmup", warmups),
                ("measured", iterations)
            ]:

                for i in range(1, count + 1):

                    # Input preparation excluded.
                    args = prepare()

                    start = time.perf_counter_ns()

                    result = function(*args)

                    elapsed = (
                        time.perf_counter_ns() - start
                    )

                    elapsed_ms = elapsed / 1_000_000

                    writer.writerow({
                        "operation": name,
                        "phase": phase,
                        "iteration": i,
                        "elapsed_ns": elapsed,
                        "elapsed_ms": elapsed_ms
                    })

                    raw_file.flush()

                    if phase == "measured":
                        timings.append(elapsed_ms)

                    del result

            row = {
                "operation": name,
                "iterations": len(timings),
                "mean_ms": statistics.mean(timings),
                "std_ms": statistics.stdev(timings),
                "median_ms": statistics.median(timings),
                "min_ms": min(timings),
                "max_ms": max(timings)
            }

            summary.append(row)

            print(
                f"Mean: {row['mean_ms']:.9f} ms | "
                f"SD: {row['std_ms']:.9f} ms",
                flush=True
            )

    with open(
        output / "summary_results.csv",
        "w",
        newline=""
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(summary[0])
        )

        writer.writeheader()
        writer.writerows(summary)

    write_json(
        output / "run_status.json",
        {
            "status": "completed",
            "mode": "pilot" if pilot else "final",
            "operations": len(operations),
            "warmup_executions": len(operations) * warmups,
            "measured_executions": len(operations) * iterations,
            "gaussian_setup_excluded": True,
            "arithmetic_input_preparation_excluded": True
        }
    )

    print("\nBENCHMARK COMPLETED")
    print("Results:", output)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--config",
        default=str(ROOT / "config.json")
    )

    parser.add_argument(
        "--validate-only",
        action="store_true"
    )

    parser.add_argument(
        "--pilot",
        action="store_true"
    )

    args = parser.parse_args()

    try:
        cfg = load_config(args.config)
    except (ValueError, TypeError, KeyError) as error:
        parser.exit(
            2,
            f"CONFIGURATION ERROR: {error}\n"
        )

    print("Configuration validation: PASS")

    if args.validate_only:
        return

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S_%fZ"
    )

    mode = "pilot" if args.pilot else "final"

    output = ROOT / "results" / f"{mode}_{stamp}"

    run_benchmark(
        cfg,
        output,
        pilot=args.pilot
    )


if __name__ == "__main__":
    main()
