# Parallel Hash Tree Performance Analysis

An experimental study of the performance and scalability of
multithreaded hash trees using C and POSIX threads across
two Linux computing environments.

## Key Results

| Metric | Result |
| --- | ---: |
| Benchmark measurements | 300 |
| Experimental configurations | 60 |
| Computing environments | 2 |
| Trials per configuration | 5 |
| Peak validated computational speedup | 28.44x |
| Peak validated computational throughput | 21.18 GiB/s |

Peak performance was achieved with a 2 GiB input and 64 threads.
Timing excludes initial file loading and buffer allocation.

## Implementation

- C and POSIX threads (pthread_create and pthread_join).
- Complete binary tree of worker threads.
- Equal-sized partitions of a shared input buffer.
- Jenkins one-at-a-time hashing.
- Hierarchical aggregation of intermediate hashes.
- CLOCK_MONOTONIC computation timing.

## Experimental Methodology

| Parameter | Primary system | Supplementary system |
| --- | --- | --- |
| CPU | AMD EPYC 7443P | Intel Xeon Silver 4314 |
| CPU resources | 24 cores / 48 logical CPUs | 2 vCPUs |
| Thread counts | 1, 4, 16, 32, 64 | 1, 2, 4, 16, 32, 64, 128 |
| Measurements | 125 | 175 |

Five input datasets ranging from 256 MiB to approximately
3.48 GiB were evaluated using five trials per configuration.

Benchmarking was automated using Bash. Statistical analysis
and visualization used Python, pandas, NumPy, and Matplotlib.

## Performance Results

### Parallel Speedup

![Speedup](figures/speedup.png)

### Computational Throughput

![Throughput](figures/throughput.png)

### Parallel Efficiency

![Efficiency](figures/efficiency.png)

### Supplementary System Scalability

![Supplementary speedup](figures/net02_speedup.png)

## Principal Findings

- Parallel execution substantially reduced computation time.
- Increasing thread counts produced diminishing returns.
- Higher thread counts did not consistently improve performance.
- The 2-vCPU system demonstrated limited parallel scalability.
- All 125 overlapping trial records produced matching hashes
  across the two computing environments.

## Repository Contents

| File | Description |
| --- | --- |
| htree.c | Multithreaded C implementation |
| benchmark*.sh | Benchmark automation |
| analyze*.py | Statistical analysis and validation |
| plot*.py | Performance visualization |
| combined_results.csv | Primary measurements |
| net02_combined.csv | Supplementary measurements |
| summary.csv | Primary performance statistics |
| net02_summary.csv | Supplementary performance statistics |
| figures/ | Performance graphs |
| report/ | Technical report |
| requirements.txt | Recorded Python dependencies |

Individual benchmark CSV files are retained for traceability.
Pilot measurements are excluded from the formal analysis.

## Build and Run

Requires Linux, GCC, and POSIX thread support.

```sh
gcc -O2 -Wall -Wextra -pthread htree.c -o htree_bench
./htree_bench input.bin 4
```

The input size must be evenly divisible by the thread count.

## Reproducing the Analysis

The original analysis environment used Python 3.9.25.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analyze.py
python analyze_net02.py
python plot_results.py
python plot_net02.py
```

The included CSV files allow regeneration of statistics and
figures without the original input datasets.

The original benchmark scripts expect the executable, input
datasets, and applicable reference files in the parent directory.
Original datasets and reference files are not distributed.
Exact benchmark reproduction requires those files and comparable
computing environments.

## Limitations

- Timing excludes initial file loading and buffer allocation.
- Input partitions must be evenly divisible.
- The largest dataset (tc5) remains provisional due to an
  unresolved reference hash discrepancy.
- Hash values can differ across thread counts.
- The hashing algorithm is non-cryptographic.
- Hardware and virtualization differences prevent a controlled
  CPU-count-only comparison.
- Five trials per configuration provide descriptive statistics,
  not broad statistical guarantees.

## Academic Attribution

This project originated from a university Systems Programming
assignment involving instructor-provided starter code and a
specified hash tree aggregation algorithm.

The implementation integration, benchmark automation, experimental
analysis, visualization, and technical report were developed
as part of this project.

Publication permission was obtained from the course instructor.

## Author

Siddharth Singh

December 2026
