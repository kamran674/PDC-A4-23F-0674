# 23f-0674-A4-7B — Parallel Performance Analyzer

## Project description

This project compares a serial implementation with a multiprocessing implementation of **Option 2: Count of prime numbers up to n**. It measures execution time for `n = 10^6, 10^7, 10^8` and process counts `p = 1, 2, 4, 8`. Each configuration is repeated five times and the median is used for metric calculations.

The implementation uses a segmented Sieve of Eratosthenes. The serial version runs in one process. The parallel version partitions the interval into disjoint segments and counts primes with Python multiprocessing workers.

## Machine specifications

Run `python src/main.py` to print and save detected machine details in `results/machine\\\_specs.txt`. Review those details and include the actual CPU model, physical/logical cores, RAM, and OS here before submission.

* CPU model: **Fill from your machine**
* Cores / threads: **Fill from your machine**
* RAM: **Fill from your machine**
* OS: **Fill from your machine**

## Installation

Python 3.9 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\\\\Scripts\\\\Activate.ps1`.

## Run the complete project

From the repository root:

```bash
python src/main.py
```

This one command:

1. Runs serial and multiprocessing benchmarks.
2. Saves every measurement in `results/raw\\\_timings.csv`.
3. Computes median-based metrics in `results/metrics.csv`.
4. Prints a metrics table and a rough efficiency-size estimate.
5. Generates all plots in `figures/`.

A short smoke test is available with:

```bash
python src/main.py --quick
```

Do not use `--quick` for final submission measurements.

## Metrics

For each `n` and `p`, the metrics module computes:

* Speedup: `S = T\\\_S / T\\\_P`
* Efficiency: `E = S / p`
* Cost: `C = p \\\* T\\\_P`
* Total overhead: `T\\\_o = p \\\* T\\\_P - T\\\_S`
* Amdahl serial fraction: `f = (1/S - 1/p) / (1 - 1/p)`

Amdahl's serial-fraction formula is undefined at `p = 1`; the CSV and terminal table show it as N/A for that case. Negative overhead or efficiency above 1 can occur in measured data due to timing noise, cache effects, or differences between the serial and multiprocessing execution paths; discuss such observations rather than hiding them.

## Results

Terminal output (median of 5 runs):

```
        n  p    T\\\_S    T\\\_P  speedup  efficiency   cost  overhead  serial\\\_fraction
  1000000  1 0.0035 0.0044   0.7982      0.7982 0.0044    0.0009              NaN
  1000000  2 0.0035 0.0060   0.5885      0.2943 0.0120    0.0085           2.3982
  1000000  4 0.0035 0.0036   0.9741      0.2435 0.0146    0.0110           1.0355
  1000000  8 0.0035 0.0059   0.5961      0.0745 0.0476    0.0440           1.7743
 10000000  1 0.0412 0.0409   1.0073      1.0073 0.0409   -0.0003              NaN
 10000000  2 0.0412 0.0401   1.0290      0.5145 0.0801    0.0389           0.9437
 10000000  4 0.0412 0.0316   1.3057      0.3264 0.1263    0.0850           0.6879
 10000000  8 0.0412 0.0423   0.9747      0.1218 0.3383    0.2970           1.0297
100000000  1 0.5180 0.5896   0.8784      0.8784 0.5896    0.0717              NaN
100000000  2 0.5180 0.4287   1.2082      0.6041 0.8574    0.3395           0.6554
100000000  4 0.5180 0.2788   1.8581      0.4645 1.1150    0.5971           0.3842
100000000  8 0.5180 0.3602   1.4378      0.1797 2.8820    2.3640           0.6520Figures

### Execution time vs. p

!\[Execution time vs p](figures/execution\_time\_vs\_p.png)

### Speedup vs. p

!\[Speedup vs p](figures/speedup\_vs\_p.png)

### Efficiency vs. p

!\[Efficiency vs p](figures/efficiency\_vs\_p.png)

### Total overhead vs. p

!\[Total overhead vs p](figures/total\_overhead\_vs\_p.png)

### Performance dashboard

!\[Performance dashboard](figures/performance\_dashboard.png)

## Analysis (complete after measuring on your machine)

Discuss the actual trends shown by your plots and metrics. Address all of the following in at least 250 words:

1. **Overhead sources:** process creation, worker startup, task scheduling, inter-process communication, serialization, memory allocation, and result collection.
2. **Efficiency trends:** explain whether efficiency falls as p increases and whether larger n improves utilization.
3. **Scalability limits:** discuss CPU core count, memory bandwidth, cache effects, scheduling, and Amdahl's Law.
4. **Speedup curve:** explain what the measured speedup says about the parallel fraction of this workload, and compare measured speedup with the ideal linear line.
5. **Anomalies:** explain any superlinear speedup, negative overhead, or noisy timing results rather than treating them as guaranteed behavior.

Do not write generic conclusions that contradict your measured results. Use the actual CSV and plots.

## Repository structure

```text
PDC-A4-23f-0674/
├── src/
│   ├── main.py
│   ├── metrics.py
│   └── plot.py
├── results/
│   ├── raw\\\_timings.csv
│   ├── metrics.csv
│   └── machine\\\_specs.txt
├── figures/
├── README.md
├── requirements.txt
└── .gitignore
```

## Git commit history

Make at least 10 meaningful commits across different work sessions. Do not create all commits in one sitting just to satisfy the requirement. Suggested milestones:

1. `Create repository structure and project documentation`
2. `Implement optimized serial prime counting`
3. `Add multiprocessing segmented sieve`
4. `Add benchmark repetitions and median-ready raw CSV output`
5. `Add speedup and efficiency calculations`
6. `Add cost and overhead metrics`
7. `Add Amdahl serial fraction calculation`
8. `Generate execution time and speedup plots`
9. `Generate efficiency and overhead plots`
10. `Add combined performance dashboard`
11. `Document measured results and performance analysis`

Initialize Git, commit genuine completed milestones over separate sessions, and push to a public GitHub repository named `PDC-A4-23f-0674`. Include the `.git` directory when creating the final ZIP so the commit history is preserved.

