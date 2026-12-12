"""
dataset_generator.py
Deterministic synthetic dataset generator for CARWORKSHOP (INF203 DAA).
Supports two distinct graph topologies:
1. Business-Model Graph (multi_parent=False): Each queue record references at most
   one parent_ref_id, producing E <= V - 1 edges in DAG mode (E <= V in cyclic mode).
2. Stress-Test Graph (multi_parent=True, edge_multiplier=4): Simulates multi-reference
   load testing with E = 4V directed edges.
3. Guaranteed Forward-Path Cycle Injection: When allow_cycle=True, injects a back edge
   (w, u) only between vertices connected by a verified forward path u -> ... -> w.
"""

from collections import deque
import random


def _has_forward_path(adj_list, src, dst):
    """Checks via BFS whether a directed forward path exists from src to dst."""
    visited = {src}
    queue = deque([src])
    while queue:
        curr = queue.popleft()
        if curr == dst:
            return True
        for nxt in adj_list.get(curr, []):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return False


def generate_workshop_dataset(
    num_nodes,
    edge_multiplier=4,
    multi_parent=True,
    allow_cycle=False,
    seed=42,
):
    """
    Generates synthetic workshop queue records and directed graph edges.

    Parameters:
        num_nodes (int): Number of queue vertices V (and records n).
        edge_multiplier (int): Target edge ratio E = edge_multiplier * V when multi_parent=True.
        multi_parent (bool): If False, enforces single parent_ref_id per record (E <= V - 1).
                             If True, generates multi-reference stress-test edges (E = 4V).
        allow_cycle (bool): If True, guarantees at least one valid directed cycle by adding
                            a back edge along an existing forward path.
        seed (int): Deterministic PRNG seed.

    Returns:
        tuple: (records_list, extra_edges_list, actual_edge_count)
    """
    rng = random.Random(seed)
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
        records.append({
            "queue_id": nid,
            "queue_type": q_type,
            "time_slot": slot_time,
            "bay_id": rng.choice(bays),
            "mechanic_id": rng.choice(mechanics),
            "parent_ref_id": None,
            "status": rng.choice(statuses),
        })

    adj_list = {nid: [] for nid in node_ids}
    edges_set = set()

    if not multi_parent:
        # Business-model constraint: at most 1 parent_ref_id per record (E <= V - 1 for DAG)
        for v_idx in range(1, num_nodes):
            if rng.random() < 0.85:
                u_idx = rng.randrange(0, v_idx)
                u_id, v_id = node_ids[u_idx], node_ids[v_idx]
                records[v_idx]["parent_ref_id"] = u_id
                edges_set.add((u_id, v_id))
                adj_list[u_id].append(v_id)
    else:
        # Multi-parent stress test: target E = edge_multiplier * V directed DAG edges (u < v)
        target_edges = num_nodes * edge_multiplier
        max_dag_edges = (num_nodes * (num_nodes - 1)) // 2
        actual_target = min(target_edges, max_dag_edges)

        while len(edges_set) < actual_target:
            u_idx = rng.randrange(0, num_nodes - 1)
            v_idx = rng.randrange(u_idx + 1, num_nodes)
            u_id, v_id = node_ids[u_idx], node_ids[v_idx]
            if (u_id, v_id) not in edges_set:
                edges_set.add((u_id, v_id))
                adj_list[u_id].append(v_id)
                if records[v_idx]["parent_ref_id"] is None:
                    records[v_idx]["parent_ref_id"] = u_id

    if allow_cycle and num_nodes >= 2:
        # Guarantee a valid cycle by finding an existing forward path u -> ... -> w and adding (w, u)
        candidates = [(u, v) for (u, v) in edges_set]
        rng.shuffle(candidates)
        injected = False
        for u_id, v_id in candidates:
            reachable_from_v = [
                nid for nid in node_ids
                if nid != u_id and nid != v_id and _has_forward_path(adj_list, v_id, nid)
            ]
            if reachable_from_v:
                w_id = reachable_from_v[0]
                if (w_id, u_id) not in edges_set:
                    edges_set.add((w_id, u_id))
                    adj_list[w_id].append(u_id)
                    injected = True
                    break
        if not injected and candidates:
            u_id, v_id = candidates[0]
            if (v_id, u_id) not in edges_set:
                edges_set.add((v_id, u_id))
                adj_list[v_id].append(u_id)

    extra_edges = [
        (u, v) for (u, v) in sorted(edges_set)
        if next(r["parent_ref_id"] for r in records if r["queue_id"] == v) != u
    ]
    return records, extra_edges, len(edges_set)