from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
METRICS_CSV = ROOT / "results" / "metrics.csv"
FIGURES = ROOT / "figures"


def load_metrics():
    with METRICS_CSV.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        for key in ("n", "p"):
            row[key] = int(row[key])
        for key in (
            "parallel_time_sec", "speedup", "efficiency",
            "total_overhead_sec"
        ):
            row[key] = float(row[key])
    return rows


def generate_plots():
    if not METRICS_CSV.exists():
        raise FileNotFoundError("Run src/main.py first to create metrics.csv")

    FIGURES.mkdir(parents=True, exist_ok=True)
    rows = load_metrics()
    sizes = sorted({r["n"] for r in rows})
    process_counts = sorted({r["p"] for r in rows})

    def series(metric, n):
        subset = sorted(
            (r for r in rows if r["n"] == n), key=lambda r: r["p"]
        )
        return [r["p"] for r in subset], [r[metric] for r in subset]

    # (i) Execution time vs p.
    fig, ax = plt.subplots(figsize=(8, 5))
    for n in sizes:
        x, y = series("parallel_time_sec", n)
        ax.plot(x, y, marker="o", label=f"n={n:,}")
    ax.set_title("Execution Time vs. Number of Processes")
    ax.set_xlabel("Number of processes (p)")
    ax.set_ylabel("Execution time (seconds)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "execution_time_vs_p.png", dpi=160)
    plt.close(fig)

    # (ii) Speedup vs p, including ideal linear speedup.
    fig, ax = plt.subplots(figsize=(8, 5))
    for n in sizes:
        x, y = series("speedup", n)
        ax.plot(x, y, marker="o", label=f"Measured n={n:,}")
    ax.plot(process_counts, process_counts, "k--",
            label="Ideal linear speedup")
    ax.set_title("Speedup vs. Number of Processes")
    ax.set_xlabel("Number of processes (p)")
    ax.set_ylabel("Speedup (T_S / T_P)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "speedup_vs_p.png", dpi=160)
    plt.close(fig)

    # (iii) Efficiency vs p.
    fig, ax = plt.subplots(figsize=(8, 5))
    for n in sizes:
        x, y = series("efficiency", n)
        ax.plot(x, y, marker="o", label=f"n={n:,}")
    ax.axhline(0.6, linestyle="--", color="gray",
               label="Target efficiency = 0.60")
    ax.set_title("Parallel Efficiency vs. Number of Processes")
    ax.set_xlabel("Number of processes (p)")
    ax.set_ylabel("Efficiency (unitless)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "efficiency_vs_p.png", dpi=160)
    plt.close(fig)

    # (iv) Total overhead vs p.
    fig, ax = plt.subplots(figsize=(8, 5))
    for n in sizes:
        x, y = series("total_overhead_sec", n)
        ax.plot(x, y, marker="o", label=f"n={n:,}")
    ax.set_title("Total Parallel Overhead vs. Number of Processes")
    ax.set_xlabel("Number of processes (p)")
    ax.set_ylabel("Total overhead (seconds)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES / "total_overhead_vs_p.png", dpi=160)
    plt.close(fig)

    # (v) Dashboard containing all four plots.
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    specifications = [
        ("parallel_time_sec", "Execution Time vs. p",
         "Execution time (seconds)"),
        ("speedup", "Speedup vs. p", "Speedup (T_S / T_P)"),
        ("efficiency", "Efficiency vs. p", "Efficiency (unitless)"),
        ("total_overhead_sec", "Total Overhead vs. p",
         "Total overhead (seconds)"),
    ]
    for ax, (metric, title, ylabel) in zip(axes.flat, specifications):
        for n in sizes:
            x, y = series(metric, n)
            ax.plot(x, y, marker="o", label=f"n={n:,}")
        if metric == "speedup":
            ax.plot(process_counts, process_counts, "k--",
                    label="Ideal linear")
        if metric == "efficiency":
            ax.axhline(0.6, linestyle="--", color="gray",
                       label="Target 0.60")
        ax.set_title(title)
        ax.set_xlabel("Number of processes (p)")
        ax.set_ylabel(ylabel)
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    fig.suptitle("Parallel Performance Analyzer Dashboard", fontsize=15)
    fig.tight_layout()
    fig.savefig(FIGURES / "performance_dashboard.png", dpi=160)
    plt.close(fig)

    print(f"\nFive figures generated in: {FIGURES}")


if __name__ == "__main__":
    generate_plots()
