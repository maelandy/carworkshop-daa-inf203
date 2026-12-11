"""
dataset_generator.py
Deterministic synthetic dataset generator for CARWORKSHOP (INF203 DAA).
Generates directed graphs with E = 4 * V edges (both DAG and cyclic variants)
as well as synthetic workshop queue records for Merge Sort benchmarking.
"""

import json
import random


def generate_workshop_dataset(num_nodes, edge_multiplier=4, allow_cycle=False, seed=42):
    """
    Generate synthetic workshop queue records and a directed reference graph
    with V = num_nodes and E = edge_multiplier * V edges.

    Parameters:
        num_nodes (int): Number of queue entities (V or n).
        edge_multiplier (int): Ratio of edges to vertices (default 4, so E = 4V).
        allow_cycle (bool): If False, strictly generates a Directed Acyclic Graph (DAG)
                            by enforcing u < v ordering on indices.
        seed (int): Random seed for deterministic reproducibility.

    Returns:
        tuple: (records_list, adjacency_list)
    """
    rng = random.Random(seed + num_nodes)
    target_edges = num_nodes * edge_multiplier

    bays = ["S1", "S2", "S3", "D1", "D2"]
    mechanics = ["M1", "M2", "M3"]
    statuses = ["BOOKED", "CHECKIN", "DIKERJAKAN", "QC", "SELESAI"]

    node_ids = []
    records = []

    for idx in range(num_nodes):
        if idx < max(1, num_nodes // 3):
            nid = f"BK-{idx + 1:04d}"
            q_type = "REGULER"
        else:
            nid = f"KP-{idx + 1:04d}"
            q_type = "KOMPLAIN"
        node_ids.append(nid)

        hour = 8 + (idx % 10)
        minute = (idx * 15) % 60
        slot_time = f"{hour:02d}:{minute:02d}"
        bay = rng.choice(bays)
        mech = rng.choice(mechanics)
        status = rng.choice(statuses)

        records.append([nid, q_type, slot_time, bay, mech, None, status])

    adj_list = {nid: [] for nid in node_ids}
    edges_set = set()

    if allow_cycle:
        while len(edges_set) < target_edges and num_nodes > 1:
            u_idx = rng.randrange(0, num_nodes)
            v_idx = rng.randrange(0, num_nodes)
            if u_idx != v_idx and (u_idx, v_idx) not in edges_set:
                edges_set.add((u_idx, v_idx))
    else:
        max_possible_dag_edges = (num_nodes * (num_nodes - 1)) // 2
        actual_target = min(target_edges, max_possible_dag_edges)
        while len(edges_set) < actual_target:
            u_idx = rng.randrange(0, num_nodes - 1)
            v_idx = rng.randrange(u_idx + 1, num_nodes)
            if (u_idx, v_idx) not in edges_set:
                edges_set.add((u_idx, v_idx))

    for u_idx, v_idx in sorted(edges_set):
        u_id = node_ids[u_idx]
        v_id = node_ids[v_idx]
        adj_list[u_id].append(v_id)
        if records[v_idx][5] is None:
            records[v_idx][5] = u_id

    for nid in adj_list:
        adj_list[nid].sort()

    records_tuples = [tuple(r) for r in records]
    return records_tuples, adj_list


if __name__ == "__main__":
    sample_records, sample_graph = generate_workshop_dataset(10, edge_multiplier=4, allow_cycle=False, seed=42)
    total_edges = sum(len(neighbors) for neighbors in sample_graph.values())
    print(f"Generated sample DAG: V={len(sample_graph)}, E={total_edges}")
    with open("sample_generated_10.json", "w", encoding="utf-8") as f:
        json.dump(sample_records, f, indent=2)
    print("Saved sample_generated_10.json")
