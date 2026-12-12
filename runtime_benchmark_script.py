"""
benchmark.py
Reproducible 30-repetition runtime benchmark for CARWORKSHOP (INF203 DAA).
1. Executes 5 warm-up runs inside each input scale loop prior to timed runs.
2. Uses distinct deterministic seeds per run (seed = 1000 * size + rep).
3. Measures component runtimes (graph_build, DFS, BFS, Merge Sort) AND full
   End-to-End pipeline runtime (explicitly including graph construction).
4. Exports all 120 raw rows (4 scales x 30 repetitions) to benchmark_results.csv.
"""

import csv
import gc
import statistics
import time

from carworkshop_daa import (
    bfs_min_hop_reachability,
    build_reference_graph,
    detect_cycle_dfs,
    merge_sort_schedule,
    run_end_to_end_pipeline,
)
from dataset_generator import generate_workshop_dataset


def run_benchmark(scales=(10, 50, 100, 500), repetitions=30, warmups_per_scale=5, output_csv="benchmark_results.csv"):
    raw_rows = []
    summary_stats = []

    for size in scales:
        # 1. Per-scale warm-up runs (5 iterations on current scale)
        warm_records, warm_extra, _ = generate_workshop_dataset(
            size, edge_multiplier=4, multi_parent=True, allow_cycle=False, seed=9999 + size
        )
        warm_start = warm_records[0]["queue_id"]
        for _ in range(warmups_per_scale):
            run_end_to_end_pipeline(warm_records, start_id=warm_start, extra_edges=warm_extra)

        # 2. 30 timed repetitions with unique seeds
        build_list, dfs_list, bfs_list, sort_list, e2e_list = [], [], [], [], []
        actual_edges = 0

        for rep in range(1, repetitions + 1):
            run_seed = (size * 1000) + rep
            records, extra_edges, actual_edges = generate_workshop_dataset(
                size, edge_multiplier=4, multi_parent=True, allow_cycle=False, seed=run_seed
            )
            start_node = records[0]["queue_id"]

            gc.disable()

            # Component A: Graph Construction
            t0 = time.perf_counter()
            graph = build_reference_graph(records, extra_edges=extra_edges)
            t1 = time.perf_counter()
            build_ms = (t1 - t0) * 1000.0

            # Component B: DFS 3-State Cycle Validation
            t0 = time.perf_counter()
            detect_cycle_dfs(graph)
            t1 = time.perf_counter()
            dfs_ms = (t1 - t0) * 1000.0

            # Component C: BFS Minimum-Hop Reachability
            t0 = time.perf_counter()
            bfs_min_hop_reachability(graph, start_node)
            t1 = time.perf_counter()
            bfs_ms = (t1 - t0) * 1000.0

            # Component D: Stable Merge Sort
            t0 = time.perf_counter()
            merge_sort_schedule(records)
            t1 = time.perf_counter()
            sort_ms = (t1 - t0) * 1000.0

            # End-to-End Pipeline (Explicitly includes Graph Build + DFS + BFS + Merge Sort)
            t0 = time.perf_counter()
            run_end_to_end_pipeline(records, start_id=start_node, extra_edges=extra_edges)
            t1 = time.perf_counter()
            e2e_ms = (t1 - t0) * 1000.0

            gc.enable()

            build_list.append(build_ms)
            dfs_list.append(dfs_ms)
            bfs_list.append(bfs_ms)
            sort_list.append(sort_ms)
            e2e_list.append(e2e_ms)

            raw_rows.append([
                size,
                actual_edges,
                rep,
                run_seed,
                round(build_ms, 6),
                round(dfs_ms, 6),
                round(bfs_ms, 6),
                round(sort_ms, 6),
                round(e2e_ms, 6),
            ])

        def calc_metrics(vals):
            return {
                "mean": statistics.mean(vals),
                "median": statistics.median(vals),
                "sd": statistics.stdev(vals),
                "min": min(vals),
                "max": max(vals),
            }

        summary_stats.append({
            "size": size,
            "edges": actual_edges,
            "build": calc_metrics(build_list),
            "dfs": calc_metrics(dfs_list),
            "bfs": calc_metrics(bfs_list),
            "sort": calc_metrics(sort_list),
            "e2e": calc_metrics(e2e_list),
        })

    # Write all 120 raw data rows to CSV
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "input_size",
            "edges",
            "run_id",
            "seed",
            "graph_build_ms",
            "dfs_ms",
            "bfs_ms",
            "mergesort_ms",
            "pipeline_e2e_ms",
        ])
        writer.writerows(raw_rows)

    print(f"Exported {len(raw_rows)} raw rows to {output_csv}\n")
    for s in summary_stats:
        print(f"=== Scale V/n={s['size']} (E={s['edges']}) ===")
        for label, key in [("Graph Build", "build"), ("DFS 3-State", "dfs"), ("BFS", "bfs"), ("Merge Sort", "sort"), ("Pipeline E2E", "e2e")]:
            m = s[key]
            print(
                f"  {label:<13} | Mean={m['mean']:.4f} | Median={m['median']:.4f} | "
                f"SD={m['sd']:.4f} | Min={m['min']:.4f} | Max={m['max']:.4f} ms"
            )


if __name__ == "__main__":
    run_benchmark()