"""
carworkshop_daa.py
Core algorithmic engine for CARWORKSHOP (INF203 - Design and Analysis of Algorithms).
Implements:
1. Directed graph construction (Adjacency List) supporting both single-parent
   business records (E <= V) and multi-reference stress-test graphs.
2. Iterative three-state DFS (WHITE, GRAY, BLACK) across all connected and disconnected
   components in O(V + E) time without sorting keys or hitting recursion limits.
3. Level-order BFS computing minimum hop distances in O(V + E) time, with
   visited marking upon enqueue to prevent queue duplication.
4. Recursive Merge Sort with non-strict <= tie-breaking for chronological
   slot scheduling in O(n log n) time.
"""

from collections import deque
import json


def build_reference_graph(records, extra_edges=None):
    """
    Constructs a directed adjacency list G = (V, E) where each edge (u, v)
    indicates that complaint queue v references prior queue u.
    Ensures every source and target vertex exists as a dictionary key.
    """
    graph = {}
    for rec in records:
        qid = rec["queue_id"] if isinstance(rec, dict) else rec[0]
        parent_id = rec["parent_ref_id"] if isinstance(rec, dict) else rec[5]

        if qid not in graph:
            graph[qid] = []
        if parent_id is not None:
            if parent_id not in graph:
                graph[parent_id] = []
            if qid not in graph[parent_id]:
                graph[parent_id].append(qid)

    if extra_edges:
        for u, v in extra_edges:
            if u not in graph:
                graph[u] = []
            if v not in graph:
                graph[v] = []
            if v not in graph[u]:
                graph[u].append(v)

    return graph


def detect_cycle_dfs(graph):
    """
    Detects directed cycles across all connected and disconnected components
    using three-state DFS (WHITE, GRAY, BLACK) in strict O(V + E) time.
    Uses an explicit stack to avoid Python recursion depth limits on deep chains.
    """
    state = {node: "WHITE" for node in graph}

    for start_node in graph:
        if state[start_node] != "WHITE":
            continue

        state[start_node] = "GRAY"
        path = [start_node]
        stack = [(start_node, iter(graph[start_node]))]

        while stack:
            curr, neighbors_iter = stack[-1]
            try:
                nxt = next(neighbors_iter)
                if nxt not in state:
                    state[nxt] = "WHITE"
                if state[nxt] == "GRAY":
                    idx = path.index(nxt)
                    return True, path[idx:] + [nxt]
                if state[nxt] == "WHITE":
                    state[nxt] = "GRAY"
                    path.append(nxt)
                    stack.append((nxt, iter(graph.get(nxt, []))))
            except StopIteration:
                stack.pop()
                path.pop()
                state[curr] = "BLACK"

    return False, []


def bfs_min_hop_reachability(graph, start_id):
    """
    Computes minimum hop distances from start_id to all reachable nodes
    in O(V + E) time. Marks vertices as visited immediately upon enqueue
    to avoid duplicate queue insertions on cyclic or diamond DAG topologies.
    """
    if start_id not in graph:
        return []

    visited = {start_id}
    queue = deque([(start_id, 0)])
    reachable = []

    while queue:
        curr, min_hop = queue.popleft()
        reachable.append((curr, min_hop))
        for neighbor in graph.get(curr, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, min_hop + 1))

    return reachable


def merge_sort_schedule(records):
    """
    Stably sorts workshop queue records by time_slot in O(n log n) time.
    Supports both dict records and 7-tuple records.
    """
    if len(records) <= 1:
        return list(records)

    mid = len(records) // 2
    left = merge_sort_schedule(records[:mid])
    right = merge_sort_schedule(records[mid:])
    return _merge(left, right)


def _get_slot(record):
    return record["time_slot"] if isinstance(record, dict) else record[2]


def _merge(left, right):
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        # Non-strict <= preserves original registration order on identical time slots
        if _get_slot(left[i]) <= _get_slot(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def run_end_to_end_pipeline(records, start_id="BK-001", extra_edges=None):
    """
    Executes the complete CARWORKSHOP validation and scheduling pipeline:
    1. Build directed reference graph
    2. Validate acyclicity via 3-state DFS
    3. Trace minimum-hop complaint reachability via BFS
    4. Sort daily schedule stably via Merge Sort
    """
    graph = build_reference_graph(records, extra_edges=extra_edges)
    has_cycle, cycle_chain = detect_cycle_dfs(graph)
    reachable = bfs_min_hop_reachability(graph, start_id)
    sorted_records = merge_sort_schedule(records)
    return {
        "has_cycle": has_cycle,
        "cycle_chain": cycle_chain,
        "reachable": reachable,
        "sorted_records": sorted_records,
    }


if __name__ == "__main__":
    with open("dataset_carworkshop.json", "r", encoding="utf-8") as f:
        baseline_records = json.load(f)

    result = run_end_to_end_pipeline(baseline_records, start_id="BK-001")
    print("Cycle Detected (DFS):", result["has_cycle"], result["cycle_chain"])
    print("Min-Hop Reachability from BK-001 (BFS):", result["reachable"])
    print("Sorted Schedule (Merge Sort):")
    for item in result["sorted_records"]:
        print(f"  {item['time_slot']} | {item['queue_id']} ({item['queue_type']}) | Bay {item['bay_id']}")