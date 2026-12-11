test_id,category,scenario_and_input,expected_result,actual_result,status
TC-01,Normal,"Baseline 7-node DAG, BFS from BK-001","Cycle False; 5 reachable nodes (hops 0-3)","Cycle False; 5 reachable nodes (hops 0-3)",PASS
TC-02,Stability,"Tie-breaking at 09:00 (BK-001 registered before BK-003)","BK-001 precedes BK-003 in sorted output","BK-001 at index 1, BK-003 at index 2",PASS
TC-03,Boundary,"Empty input dataset ([])","Returns [] and (False, []) without exception","No exception; empty structures returned",PASS
TC-04,Boundary,"Disconnected component (BK-002 isolated)","DFS inspects all nodes; BFS returns [('BK-002', 0)]","All components checked; [('BK-002', 0)]",PASS
TC-05,Negative/Regression,"Cyclic injection (KP-003 -> KP-001)","Cycle True & ['KP-001', 'KP-002', 'KP-003', 'KP-001']","Exact cycle chain returned in 5 iterations",PASS
TC-06,Invalid Input,"Non-existent lookup ID ('BK-999')","Returns [] safely without KeyError","Returned [] cleanly",PASS