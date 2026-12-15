import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return

    n = int(input_data[0])
    
    # Adjacency list representation
    adj = [[] for _ in range(n + 1)]
    
    idx = 1
    for _ in range(n - 1):
        u = int(input_data[idx])
        v = int(input_data[idx+1])
        idx += 2
        adj[u].append(v)
        adj[v].append(u)
        
    # BFS or DFS to find the maximum depth from node 1
    # Using an explicit stack for DFS to avoid recursion limit issues.
    # Stack stores (node, depth, parent)
    stack = [(1, 0, 0)]
    max_depth = 0
    
    while len(stack) > 0:
        u, d, p = stack.pop()
        if d > max_depth:
            max_depth = d
            
        neighbors = adj[u]
        for i in range(len(neighbors)):
            v = neighbors[i]
            if v != p:
                stack.append((v, d + 1, u))
                
    print(max_depth)

solve()
