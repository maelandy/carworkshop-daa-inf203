"""
benchmark.py
30-repetition empirical performance benchmark for CARWORKSHOP (INF203 DAA).
Measures execution time (ms) using time.perf_counter() across four input scales
(V or n = 10, 50, 100, 500 with E = 4V) and exports raw results to CSV.
"""

import csv
import gc
import statistics
import time
from collections import deque

from dataset_generator import generate_workshop_dataset


def bfs_rantai_komplain(graf, start_id):
    if start_id not in graf:
        return [], {}
    visited = {start_id}
    queue = deque([(start_id, 0)])
    urutan_kunjungan = []
    jarak_hop = {start_id: 0}

    while queue:
        curr, hop = queue.popleft()
        urutan_kunjungan.append((curr, hop))
        for neighbor in graf.get(curr, []):
            if neighbor not in visited:
                visited.add(neighbor)
                jarak_hop[neighbor] = hop + 1
                queue.append((neighbor, hop + 1))
    return urutan_kunjungan, jarak_hop


def deteksi_siklus_rujukan(graf):
    state = {node: "WHITE" for node in graf}
    siklus_ditemukan = []

    def dfs(node, path):
        state[node] = "GRAY"
        path.append(node)
        for neighbor in graf.get(node, []):
            if state[neighbor] == "GRAY":
                idx = path.index(neighbor)
                siklus_ditemukan.append(path[idx:] + [neighbor])
                return True
            elif state[neighbor] == "WHITE":
                if dfs(neighbor, path):
                    return True
        path.pop()
        state[node] = "BLACK"
        return False

    for node in sorted(graf.keys()):
        if state[node] == "WHITE":
            if dfs(node, []):
                return True, siklus_ditemukan[0]
    return False, []


def merge_sort_jadwal(data):
    if len(data) <= 1:
        return data
    mid = len(data) // 2
    kiri = merge_sort_jadwal(data[:mid])
    kanan = merge_sort_jadwal(data[mid:])
    return merge(kiri, kanan)


def merge(kiri, kanan):
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        if kiri[i][2] <= kanan[j][2]:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def run_benchmark(sizes=(10, 50, 100, 500), repetitions=30, output_csv="benchmark_results.csv"):
    raw_rows = []
    summary_rows = []

    # Warm-up pass
    warm_records, warm_graph = generate_workshop_dataset(10, edge_multiplier=4, allow_cycle=False, seed=0)
    start_node_warm = next(iter(warm_graph))
    for _ in range(5):
        bfs_rantai_komplain(warm_graph, start_node_warm)
        deteksi_siklus_rujukan(warm_graph)
        merge_sort_jadwal(warm_records)

    for size in sizes:
        records, graph = generate_workshop_dataset(size, edge_multiplier=4, allow_cycle=False, seed=42)
        num_edges = sum(len(v) for v in graph.values())
        start_node = next(iter(graph))

        bfs_times = []
        dfs_times = []
        sort_times = []
        e2e_times = []

        for rep in range(1, repetitions + 1):
            gc.disable()

            # 1. Measure BFS
            t0 = time.perf_counter()
            bfs_rantai_komplain(graph, start_node)
            t1 = time.perf_counter()
            bfs_ms = (t1 - t0) * 1000.0

            # 2. Measure DFS 3-State
            t0 = time.perf_counter()
            deteksi_siklus_rujukan(graph)
            t1 = time.perf_counter()
            dfs_ms = (t1 - t0) * 1000.0

            # 3. Measure Merge Sort
            t0 = time.perf_counter()
            merge_sort_jadwal(records)
            t1 = time.perf_counter()
            sort_ms = (t1 - t0) * 1000.0

            # 4. Measure End-to-End Pipeline
            t0 = time.perf_counter()
            deteksi_siklus_rujukan(graph)
            bfs_rantai_komplain(graph, start_node)
            merge_sort_jadwal(records)
            t1 = time.perf_counter()
            e2e_ms = (t1 - t0) * 1000.0

            gc.enable()

            bfs_times.append(bfs_ms)
            dfs_times.append(dfs_ms)
            sort_times.append(sort_ms)
            e2e_times.append(e2e_ms)

            raw_rows.append([
                size,
                num_edges,
                rep,
                round(bfs_ms, 6),
                round(dfs_ms, 6),
                round(sort_ms, 6),
                round(e2e_ms, 6),
            ])

        summary_rows.append({
            "V_or_n": size,
            "E": num_edges,
            "BFS_median": statistics.median(bfs_times),
            "BFS_mean": statistics.mean(bfs_times),
            "BFS_std": statistics.stdev(bfs_times),
            "DFS_median": statistics.median(dfs_times),
            "DFS_mean": statistics.mean(dfs_times),
            "DFS_std": statistics.stdev(dfs_times),
            "Sort_median": statistics.median(sort_times),
            "Sort_mean": statistics.mean(sort_times),
            "Sort_std": statistics.stdev(sort_times),
            "E2E_median": statistics.median(e2e_times),
        })

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "input_size_V_or_n",
            "edges_E",
            "repetition",
            "bfs_ms",
            "dfs_ms",
            "merge_sort_ms",
            "end_to_end_ms",
        ])
        writer.writerows(raw_rows)

    print("=== SUMMARY BENCHMARK (30 REPETITIONS) ===")
    for row in summary_rows:
        print(
            f"V/n={row['V_or_n']:<4} E={row['E']:<5} | "
            f"BFS med={row['BFS_median']:.4f}ms | "
            f"DFS med={row['DFS_median']:.4f}ms | "
            f"Sort med={row['Sort_median']:.4f}ms | "
            f"E2E med={row['E2E_median']:.4f}ms"
        )
    print(f"\nRaw benchmark data exported to: {output_csv}")


if __name__ == "__main__":
    run_benchmark()
