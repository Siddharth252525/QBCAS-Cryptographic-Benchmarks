#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PROFILE="${1:?Specify low or medium}"
MODE="${2:-pilot}"

case "$PROFILE" in
    low)
        CPU=0.5
        RAM=512m
        ;;
    medium)
        CPU=1.0
        RAM=2g
        ;;
    *)
        echo "Invalid profile"
        exit 1
        ;;
esac

case "$MODE" in
    pilot) ARGS=(--pilot) ;;
    final) ARGS=() ;;
    *) echo "Invalid mode"; exit 1 ;;
esac

docker run --rm \
    --name "qbcas-${PROFILE}-benchmark" \
    --cpus="$CPU" \
    --memory="$RAM" \
    --memory-swap="$RAM" \
    --network=none \
    --user "$(id -u):$(id -g)" \
    -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$ROOT/profiles/$PROFILE:/benchmark" \
    -w /benchmark \
    qbcas-benchmark:1.0 \
    sh -c '
        set -e

        STAMP=$(date -u +%Y%m%dT%H%M%S%NZ)
        META="results/resources_${STAMP}.txt"

        {
            echo "CPU quota:"
            cat /sys/fs/cgroup/cpu.max
            echo "Memory limit:"
            cat /sys/fs/cgroup/memory.max
            echo "Swap limit:"
            cat /sys/fs/cgroup/memory.swap.max
            echo "CPU statistics before:"
            cat /sys/fs/cgroup/cpu.stat
        } > "$META"

        python3 -B benchmark.py "$@"

        {
            echo "CPU statistics after:"
            cat /sys/fs/cgroup/cpu.stat
            echo "Peak memory usage:"
            cat /sys/fs/cgroup/memory.peak
            echo "Memory events:"
            cat /sys/fs/cgroup/memory.events
        } >> "$META"

        cat "$META"
    ' sh "${ARGS[@]}"
