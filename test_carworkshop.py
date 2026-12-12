"""
test_carworkshop.py
Executable unit, boundary, and regression test suite (TC-01 to TC-08) for CARWORKSHOP.
Exports verifiable test evidence to test_results.csv.
"""

import csv
import json
import unittest

from carworkshop_daa import (
    bfs_min_hop_reachability,
    build_reference_graph,
    detect_cycle_dfs,
    merge_sort_schedule,
    run_end_to_end_pipeline,
)
from dataset_generator import generate_workshop_dataset


class TestCarWorkshopAlgorithms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("dataset_carworkshop.json", "r", encoding="utf-8") as f:
            cls.baseline_records = json.load(f)
        cls.test_log = []

    @classmethod
    def tearDownClass(cls):
        with open("test_results.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["test_id", "category", "scenario", "expected_result", "actual_result", "status"])
            writer.writerows(cls.test_log)

    def log_case(self, tid, cat, desc, exp, act, status="PASS"):
        self.test_log.append([tid, cat, desc, exp, act, status])

    def test_tc01_baseline_dag_and_bfs(self):
        res = run_end_to_end_pipeline(self.baseline_records, start_id="BK-001")
        expected_bfs = [("BK-001", 0), ("KP-001", 1), ("KP-004", 1), ("KP-002", 2), ("KP-003", 3)]
        self.assertFalse(res["has_cycle"])
        self.assertEqual(res["reachable"], expected_bfs)
        self.log_case(
            "TC-01", "Normal", "Baseline 7-record DAG & BFS from BK-001",
            f"Cycle=False, {len(expected_bfs)} reachable nodes",
            f"Cycle={res['has_cycle']}, {len(res['reachable'])} reachable nodes"
        )

    def test_tc02_mergesort_multi_tie_stability(self):
        tied_records = [
            {"queue_id": "BK-10", "queue_type": "REGULER", "time_slot": "09:00", "bay_id": "S1", "mechanic_id": "M1", "parent_ref_id": None, "status": "BOOKED"},
            {"queue_id": "BK-02", "queue_type": "REGULER", "time_slot": "08:00", "bay_id": "S2", "mechanic_id": "M2", "parent_ref_id": None, "status": "BOOKED"},
            {"queue_id": "BK-20", "queue_type": "REGULER", "time_slot": "09:00", "bay_id": "S2", "mechanic_id": "M2", "parent_ref_id": None, "status": "BOOKED"},
            {"queue_id": "BK-30", "queue_type": "REGULER", "time_slot": "09:00", "bay_id": "S3", "mechanic_id": "M3", "parent_ref_id": None, "status": "BOOKED"},
            {"queue_id": "KP-01", "queue_type": "KOMPLAIN", "time_slot": "09:00", "bay_id": "D1", "mechanic_id": "M1", "parent_ref_id": "BK-10", "status": "BOOKED"},
        ]
        sorted_out = merge_sort_schedule(tied_records)
        order_ids = [r["queue_id"] for r in sorted_out]
        expected_ids = ["BK-02", "BK-10", "BK-20", "BK-30", "KP-01"]
        self.assertEqual(order_ids, expected_ids)
        self.log_case(
            "TC-02", "Stability", "Merge Sort 4-way tie-breaking at 09:00",
            str(expected_ids), str(order_ids)
        )

    def test_tc03_empty_dataset_boundary(self):
        res = run_end_to_end_pipeline([], start_id="BK-001")
        self.assertFalse(res["has_cycle"])
        self.assertEqual(res["reachable"], [])
        self.assertEqual(res["sorted_records"], [])
        self.log_case(
            "TC-03", "Boundary", "Empty input dataset ([])",
            "Cycle=False, Reachable=[], Sorted=[]",
            f"Cycle={res['has_cycle']}, Reachable={res['reachable']}, Sorted={res['sorted_records']}"
        )

    def test_tc04_isolated_node_boundary(self):
        graph = build_reference_graph(self.baseline_records)
        reach = bfs_min_hop_reachability(graph, "BK-002")
        self.assertEqual(reach, [("BK-002", 0)])
        self.log_case(
            "TC-04", "Boundary", "Isolated regular booking BK-002",
            "[('BK-002', 0)]", str(reach)
        )

    def test_tc05_cyclic_graph_dfs_and_bfs_assertion(self):
        cyclic_records = [dict(r) for r in self.baseline_records]
        cyclic_records.append({
            "queue_id": "KP-001-LOOP", "queue_type": "KOMPLAIN", "time_slot": "12:00",
            "bay_id": "D1", "mechanic_id": "M1", "parent_ref_id": "KP-003", "status": "BOOKED"
        })
        graph = build_reference_graph(cyclic_records, extra_edges=[("KP-003", "KP-001")])
        has_cycle, chain = detect_cycle_dfs(graph)
        bfs_out = bfs_min_hop_reachability(graph, "BK-001")
        visited_nodes = [node for node, _ in bfs_out]

        self.assertTrue(has_cycle)
        self.assertEqual(chain, ["KP-001", "KP-002", "KP-003", "KP-001"])
        self.assertEqual(len(visited_nodes), len(set(visited_nodes)))
        self.log_case(
            "TC-05", "Regression/Cycle", "Cyclic graph KP-003->KP-001 (DFS + BFS duplicate check)",
            "Cycle=True, unique BFS nodes=6",
            f"Cycle={has_cycle}, chain={chain}, unique_bfs_nodes={len(visited_nodes)}"
        )

    def test_tc06_nonexistent_lookup_id(self):
        graph = build_reference_graph(self.baseline_records)
        reach = bfs_min_hop_reachability(graph, "BK-999")
        self.assertEqual(reach, [])
        self.log_case(
            "TC-06", "Invalid Input", "BFS lookup for nonexistent ID BK-999",
            "[]", str(reach)
        )

    def test_tc07_disconnected_component_cycle(self):
        records = [dict(r) for r in self.baseline_records] + [
            {"queue_id": "X1", "queue_type": "KOMPLAIN", "time_slot": "13:00", "bay_id": "D2", "mechanic_id": "M3", "parent_ref_id": "X2", "status": "BOOKED"},
            {"queue_id": "X2", "queue_type": "KOMPLAIN", "time_slot": "13:30", "bay_id": "D2", "mechanic_id": "M3", "parent_ref_id": "X1", "status": "BOOKED"},
        ]
        graph = build_reference_graph(records)
        has_cycle, chain = detect_cycle_dfs(graph)
        self.assertTrue(has_cycle)
        self.assertEqual(set(chain), {"X1", "X2"})
        self.log_case(
            "TC-07", "Disconnected Graph", "Cycle inside isolated disconnected component (X1 <-> X2)",
            "Cycle=True on {X1, X2}", f"Cycle={has_cycle}, chain={chain}"
        )

    def test_tc08_deep_chain_iterative_dfs_safety(self):
        deep_records, extra, _ = generate_workshop_dataset(2500, multi_parent=False, allow_cycle=False, seed=7)
        graph = build_reference_graph(deep_records, extra_edges=extra)
        has_cycle, _ = detect_cycle_dfs(graph)
        self.assertFalse(has_cycle)
        self.log_case(
            "TC-08", "Scale/Depth", "2,500-node deep graph (exceeds default Python recursion limit)",
            "Cycle=False without RecursionError", f"Cycle={has_cycle}"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)