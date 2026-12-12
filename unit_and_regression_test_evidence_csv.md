test_id,category,scenario,expected_result,actual_result,status
TC-01,Normal,Baseline 7-record DAG & BFS from BK-001,"Cycle=False, 5 reachable nodes","Cycle=False, 5 reachable nodes",PASS
TC-02,Stability,Merge Sort 4-way tie-breaking at 09:00,"['BK-02', 'BK-10', 'BK-20', 'BK-30', 'KP-01']","['BK-02', 'BK-10', 'BK-20', 'BK-30', 'KP-01']",PASS
TC-03,Boundary,Empty input dataset ([]),"Cycle=False, Reachable=[], Sorted=[]","Cycle=False, Reachable=[], Sorted=[]",PASS
TC-04,Boundary,Isolated regular booking BK-002,"[('BK-002', 0)]","[('BK-002', 0)]",PASS
TC-05,Regression/Cycle,Cyclic graph KP-003->KP-001 (DFS + BFS duplicate check),"Cycle=True, unique BFS nodes=6","Cycle=True, chain=['KP-001', 'KP-002', 'KP-003', 'KP-001'], unique_bfs_nodes=6",PASS
TC-06,Invalid Input,BFS lookup for nonexistent ID BK-999,[],[],PASS
TC-07,Disconnected Graph,Cycle inside isolated disconnected component (X1 <-> X2),"Cycle=True on {X1, X2}","Cycle=True, chain=['X2', 'X1', 'X2']",PASS
TC-08,Scale/Depth,"2,500-node deep graph (exceeds default Python recursion limit)",Cycle=False without RecursionError,Cycle=False,PASS