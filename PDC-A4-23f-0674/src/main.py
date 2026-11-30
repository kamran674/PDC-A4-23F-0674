from __future__ import annotations

import argparse
import csv
import os
import platform
import statistics
import sys
import time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RAW_CSV = RESULTS / "raw_timings.csv"

SIZES = [10**6, 10**7, 10**8]
PROCESS_COUNTS = [1, 2, 4, 8]
REPEATS = 5

_BASE_PRIMES = []


def base_primes(limit: int) -> list[int]:
    """Return all primes <= limit using an odd-only bytearray sieve."""
    if limit < 2:
        return []
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for number in range(2, int(limit**0.5) + 1):
        if sieve[number]:
            start = number * number
            sieve[start:limit + 1:number] = (
                b"\x00" * (((limit - start) // number) + 1)
            )
    return [i for i, flag in enumerate(sieve) if flag]


def count_segment(bounds: tuple[int, int], primes: list[int]) -> int:
    """Count primes in the inclusive interval [low, high]."""
    low, high = bounds
    low = max(low, 2)
    if low > high:
        return 0

    flags = bytearray(b"\x01") * (high - low + 1)
    for prime in primes:
        first = max(prime * prime, ((low + prime - 1) // prime) * prime)
        if first <= high:
            flags[first - low::prime] = (
                b"\x00" * (((high - first) // prime) + 1)
            )
    return sum(flags)


def serial_prime_count(n: int) -> int:
    """Single-process segmented sieve; no multiprocessing overhead."""
    primes = base_primes(int(n**0.5))
    return count_segment((2, n), primes)


def _init_worker(primes: list[int]) -> None:
    global _BASE_PRIMES
    _BASE_PRIMES = primes


def _count_worker(bounds: tuple[int, int]) -> int:
    return count_segment(bounds, _BASE_PRIMES)


def parallel_prime_count(n: int, workers: int) -> int:
    """Count primes using a process pool and disjoint inclusive segments."""
    primes = base_primes(int(n**0.5))
    total_numbers = max(0, n - 1)  # integers 2..n inclusive
    if total_numbers == 0:
        return 0

    chunk = (total_numbers + workers - 1) // workers
    segments = []
    for worker in range(workers):
        low = 2 + worker * chunk
        high = min(n, low + chunk - 1)
        if low <= n:
            segments.append((low, high))

    # Pool startup, task distribution, and collection are included in timing.
    with Pool(processes=workers, initializer=_init_worker, initargs=(primes,)) as pool:
        return sum(pool.map(_count_worker, segments))


def append_timing(writer: csv.writer, workload: str, n: int,
                  p: int, run: int, elapsed: float) -> None:
    writer.writerow([workload, n, p, run, f"{elapsed:.9f}"])


def run_benchmarks(quick: bool = False) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    sizes = [10**6] if quick else SIZES
    process_counts = [1, 2] if quick else PROCESS_COUNTS
    repeats = 1 if quick else REPEATS

    with RAW_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["workload", "n", "p", "run", "time_sec"])

        for n in sizes:
            print(f"\n=== Prime counting: n={n:,} ===")

            # Serial baseline T_S: fastest single-process sieve implementation.
            for run in range(1, repeats + 1):
                start = time.perf_counter()
                result = serial_prime_count(n)
                elapsed = time.perf_counter() - start
                append_timing(writer, "serial", n, 1, run, elapsed)
                print(f"Serial run {run}/{repeats}: {elapsed:.6f}s "
                      f"(count={result:,})")

            # Multiprocessing implementation, including p=1 as requested.
            for p in process_counts:
                for run in range(1, repeats + 1):
                    start = time.perf_counter()
                    result = parallel_prime_count(n, p)
                    elapsed = time.perf_counter() - start
                    append_timing(writer, "parallel", n, p, run, elapsed)
                    print(f"Parallel p={p}, run {run}/{repeats}: "
                          f"{elapsed:.6f}s (count={result:,})")

    print(f"\nRaw measurements saved to: {RAW_CSV}")


def machine_specs() -> str:
    cpu = platform.processor() or "Not reported by operating system"
    cores = os.cpu_count() or "Unknown"
    ram = "Unknown"
    try:
        if sys.platform.startswith("linux"):
            with open("/proc/meminfo", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        ram_gib = int(line.split()[1]) / (1024 * 1024)
                        ram = f"{ram_gib:.1f} GiB"
                        break
    except OSError:
        pass
    return (
        f"OS: {platform.platform()}\n"
        f"CPU model: {cpu}\n"
        f"Logical CPU threads: {cores}\n"
        f"RAM: {ram}\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the PDC parallel performance analyzer."
    )
    parser.add_argument(
        "--quick", action="store_true",
        help="Run a small smoke test (n=1,000,000; p=1,2; one repetition)."
    )
    args = parser.parse_args()

    print("Machine specifications:")
    print(machine_specs())
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "machine_specs.txt").write_text(
        machine_specs(), encoding="utf-8"
    )

    run_benchmarks(quick=args.quick)

    # Import after benchmark generation so the script works from the project root.
    from metrics import generate_metrics
    from plot import generate_plots

    generate_metrics()
    generate_plots()
    print("\nAll stages completed: timings, metrics, and figures.")


if __name__ == "__main__":
    main()
