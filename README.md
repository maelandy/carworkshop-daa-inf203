# CARWORKSHOP — Workshop Queue Scheduling & Complaint Reference Validation (INF203 DAA)

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![Course](https://img.shields.io/badge/Course-INF203%20DAA-orange)
![University](https://img.shields.io/badge/Universitas%20Pembangunan%20Jaya-Informatics-green)

Implementation and empirical performance evaluation of **Iterative Three-State Depth-First Search (DFS)**, **Level-Order Breadth-First Search (BFS)**, and **Stable Merge Sort** applied to an automotive workshop queue management case study (**CARWORKSHOP**).

---

## Authors & Contributors

| Name | Student ID / Role | Key Contributions |
| :--- | :--- | :--- |
| **Raka Maelandy** | `2025071006` | Directed graph modeling (Adjacency List), Iterative Three-State DFS & BFS implementation, cycle & disconnected graph edge-case testing |
| **Arsha Aldian Siapudan Siregar** | `2025071010` | Deterministic synthetic dataset generator (`business-model` & `E = 4V stress-test`), Stable Merge Sort implementation, 30-repetition benchmarking & documentation |
| **Riny Nurhajati, S.T., M.T.I.** | Course Lecturer & Supervisor | Research supervision & methodological review (`INF203 - Design and Analysis of Algorithms`, Universitas Pembangunan Jaya) |

---

## Repository Structure

```text
carworkshop-daa-inf203/
├── carworkshop_daa.py          # Core implementation (Graph Builder, Iterative 3-State DFS, BFS, Merge Sort)
├── dataset_generator.py        # Synthetic dataset generator (single-parent business mode & E=4V stress-test mode)
├── benchmark.py                # 30-repetition runtime benchmark with per-scale warm-up & full E2E timing
├── test_carworkshop.py         # Executable unittest suite covering TC-01 through TC-08
├── dataset_carworkshop.json    # Baseline 7-record workshop queue dataset (BK-001 to KP-004)
├── benchmark_results.csv       # Raw 120-row timing logs (4 scales x 30 repetitions)
├── test_results.csv            # Automated test execution evidence log (TC-01 to TC-08)
└── README.md                   # Repository documentation and reproduction instructions
```

---

## Environment & Requirements

* **Language:** Python 3.11+ (tested on Python 3.11.8, Windows 11 Pro 64-bit)
* **External Dependencies:** None. All core algorithms are implemented from scratch using only Python standard libraries (`collections.deque`, `time`, `random`, `csv`, `json`, `statistics`, `unittest`).

---

## How to Reproduce Results

1. **Clone the repository:**
   ```bash
   git clone https://github.com/maelandy/carworkshop-daa-inf203.git
   cd carworkshop-daa-inf203
   ```

2. **Run the baseline demonstration:**
   ```bash
   python carworkshop_daa.py
   ```

3. **Execute the automated unit and regression test suite (`TC-01` to `TC-08`):**
   ```bash
   python test_carworkshop.py
   ```
   *This runs all 8 unit/regression tests and updates `test_results.csv`.*

4. **Run the 30-repetition runtime benchmark (`V/n = 10, 50, 100, 500` with `E = 4V`):**
   ```bash
   python benchmark.py
   ```
   *Executes 5 warm-up runs per scale followed by 30 timed repetitions, exporting all 120 raw rows to `benchmark_results.csv`.*

---

## Summary of Experimental Findings

| Algorithm / Metric | Core Purpose | Theoretical Complexity | Median Runtime (`V/n = 500, E = 2000`) |
| :--- | :--- | :---: | :---: |
| **Graph Construction** | Builds directed adjacency list from queue records | $O(V + E)$ | `0.1779 ms` |
| **DFS (`WHITE/GRAY/BLACK`)** | Iterative cycle detection across connected & disconnected graphs | $O(V + E)$ | `0.2332 ms` |
| **BFS (Level-Order)** | Minimum hop reachability from parent booking (`BK-001`) | $O(V + E)$ | `0.1381 ms` |
| **Merge Sort (`<=`)** | Stable chronological slot ordering across multi-tie timestamps | $O(n \log n)$ | `0.5898 ms` |
| **Pipeline End-to-End** | Full execution (`Graph Build + DFS + BFS + Merge Sort`) | $O(V + E + n \log n)$ | `1.1654 ms` |
