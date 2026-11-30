from __future__ import annotations

import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "results" / "raw_timings.csv"
METRICS_CSV = ROOT / "results" / "metrics.csv"

FIELDS = [
    "workload", "n", "p", "serial_time_sec", "parallel_time_sec",
    "speedup", "efficiency", "cost_sec", "total_overhead_sec",
    "serial_fraction"
]


def speedup(t_serial: float, t_parallel: float) -> float:
    return t_serial / t_parallel


def efficiency(speedup_value: float, p: int) -> float:
    return speedup_value / p


def cost(p: int, t_parallel: float) -> float:
    return p * t_parallel


def total_overhead(p: int, t_parallel: float, t_serial: float) -> float:
    return p * t_parallel - t_serial


def amdahl_serial_fraction(speedup_value: float, p: int):
    # The formula has a zero denominator for p=1, so it is undefined there.
    if p == 1:
        return ""
    return (1.0 / speedup_value - 1.0 / p) / (1.0 - 1.0 / p)


def estimate_size_for_efficiency(t_serial: float, n: int,
                                 overhead: float) -> float:
    """
    Assume serial work grows linearly with n while measured overhead stays
    approximately fixed. E = T_S / (T_S + T_o); E >= 0.6 requires T_S >= 1.5*T_o.
    """
    if n <= 0 or t_serial <= 0:
        return float("nan")
    serial_seconds_per_item = t_serial / n
    return 1.5 * overhead / serial_seconds_per_item


def generate_metrics() -> None:
    if not RAW_CSV.exists():
        raise FileNotFoundError(f"Missing {RAW_CSV}. Run src/main.py first.")

    samples = defaultdict(list)
    with RAW_CSV.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            key = (row["workload"], int(row["n"]), int(row["p"]))
            samples[key].append(float(row["time_sec"]))

    serial_medians = {}
    parallel_medians = {}
    for (workload, n, p), values in samples.items():
        median_time = statistics.median(values)
        if workload == "serial":
            serial_medians[n] = median_time
        elif workload == "parallel":
            parallel_medians[(n, p)] = median_time

    rows = []
    for (n, p), t_parallel in sorted(parallel_medians.items()):
        if n not in serial_medians:
            raise ValueError(f"No serial baseline found for n={n}")
        t_serial = serial_medians[n]
        s = speedup(t_serial, t_parallel)
        e = efficiency(s, p)
        c = cost(p, t_parallel)
        overhead = total_overhead(p, t_parallel, t_serial)
        fraction = amdahl_serial_fraction(s, p)
        rows.append({
            "workload": "prime_count",
            "n": n,
            "p": p,
            "serial_time_sec": f"{t_serial:.9f}",
            "parallel_time_sec": f"{t_parallel:.9f}",
            "speedup": f"{s:.9f}",
            "efficiency": f"{e:.9f}",
            "cost_sec": f"{c:.9f}",
            "total_overhead_sec": f"{overhead:.9f}",
            "serial_fraction": (
                "" if fraction == "" else f"{fraction:.9f}"
            ),
        })

    METRICS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with METRICS_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print("\nMETRICS TABLE (median of recorded runs)")
    print("-" * 112)
    print(f"{'n':>12} {'p':>3} {'T_S(s)':>11} {'T_P(s)':>11} "
          f"{'Speedup':>10} {'Efficiency':>11} {'Cost(s)':>11} "
          f"{'Overhead(s)':>12} {'Amdahl f':>10}")
    print("-" * 112)
    for row in rows:
        fraction = row["serial_fraction"] or "N/A"
        print(
            f"{int(row['n']):>12,} {int(row['p']):>3} "
            f"{float(row['serial_time_sec']):>11.5f} "
            f"{float(row['parallel_time_sec']):>11.5f} "
            f"{float(row['speedup']):>10.3f} "
            f"{float(row['efficiency']):>11.3f} "
            f"{float(row['cost_sec']):>11.5f} "
            f"{float(row['total_overhead_sec']):>12.5f} "
            f"{fraction:>10}"
        )
    print("-" * 112)
    print(f"Metrics saved to: {METRICS_CSV}")

    # Bonus estimate, using the largest tested size as the overhead model.
    print("\nBONUS: Estimated n required for efficiency >= 0.60")
    largest_n = max(serial_medians)
    for (n, p), t_parallel in sorted(parallel_medians.items()):
        if n != largest_n or p == 1:
            continue
        overhead = total_overhead(p, t_parallel, serial_medians[n])
        required_n = estimate_size_for_efficiency(
            serial_medians[n], n, overhead
        )
        print(f"p={p}: approximately n >= {required_n:,.0f} "
              f"(rough constant-overhead estimate)")
