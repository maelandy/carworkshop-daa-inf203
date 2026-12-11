# CARWORKSHOP: Complaint Reference Validation and Workshop Queue Scheduling (INF203)

Implementation and empirical performance evaluation of **Three-State Depth-First Search (DFS)**, **Level-Order Breadth-First Search (BFS)**, and **Stable Merge Sort** applied to an automotive workshop queue management case study (`CARWORKSHOP`).

## Authors & Contributors
- **Raka Maelandy** (2025071006) — Graph Modeling, Three-State DFS & BFS Implementation, Cycle & Edge-Case Testing
- **Arsha Aldian Siapudan Siregar** (2025071010) — Synthetic Dataset Generator, Stable Merge Sort Implementation, 30-Repetition Benchmarking & Documentation
- **Riny Nurhajati, S.T., M.T.I.** — Course Lecturer & Research Supervisor (`INF203 - Design and Analysis of Algorithms`, Universitas Pembangunan Jaya)

## Repository Structure
```text
carworkshop-daa-inf203/
├── carworkshop_daa.py          # Core implementation (Adjacency List, DFS 3-State, BFS, Merge Sort)
├── dataset_generator.py        # Deterministic synthetic dataset generator (seed=42, E = 4V)
├── benchmark.py                # 30-repetition runtime benchmark script using time.perf_counter()
├── dataset_carworkshop.json    # Baseline 7-record workshop queue dataset (BK-001 to KP-004)
├── benchmark_results.csv       # Raw benchmark execution statistics across 4 input scales
├── test_results.csv            # Functional, boundary, and regression test evidence (TC-01 to TC-06)
└── README.md                   # Repository documentation and reproduction guide
```

## Environment & Requirements
- **Language:** Python 3.11+ (tested on Python 3.11.8, Windows 11 Pro 64-bit)
- **External Dependencies:** None. All core algorithms are implemented from scratch using only Python standard libraries (`collections.deque`, `time`, `random`, `csv`, `json`).

## How to Reproduce Results
1. **Clone the repository:**
   ```bash
   git clone https://github.com/rakamaelandy/carworkshop-daa-inf203.git
   cd carworkshop-daa-inf203
   ```
2. **Run the baseline verification and test suite (`TC-01` to `TC-06`):**
   ```bash
   python carworkshop_daa.py
   ```
3. **Run the 30-repetition runtime benchmark (`V/n = 10, 50, 100, 500` with `E = 4V`):**
   ```bash
   python benchmark.py
   ```
   This reproduces the timing metrics recorded in `benchmark_results.csv`.

## Summary of Experimental Findings
- **Cycle Validation (DFS `WHITE/GRAY/BLACK`):** Accurately identifies directed back edges across connected and disconnected components in $O(V + E)$ time (`0.2328 ms` median at $V=500, E=2000$).
- **Complaint Impact Reachability (BFS):** Computes minimum hop distances from parent bookings (`BK-001`) to downstream complaint queues in $O(V + E)$ time (`0.1378 ms` median at $V=500, E=2000$).
- **Chronological Slot Ordering (Merge Sort):** Preserves registration tie-breaking stability across identical time slots (`09:00`) in $O(n \log n)$ time (`0.5877 ms` median at $n=500$).