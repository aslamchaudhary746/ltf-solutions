import sys
from collections import deque

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    N = int(input_data[idx])
    idx += 1
    
    adj = [[] for _ in range(N + 1)]
    for _ in range(N - 1):
        u = int(input_data[idx])
        v = int(input_data[idx+1])
        idx += 2
        adj[u].append(v)
        adj[v].append(u)
        
    max_at_level = []
    visited = [False] * (N + 1)
    
    queue = deque([1])
    visited[1] = True
    
    while queue:
        level_size = len(queue)
        max_val = 0
        
        for _ in range(level_size):
            node = queue.popleft()
            if node > max_val:
                max_val = node
                
            for neighbor in adj[node]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    queue.append(neighbor)
                    
        max_at_level.append(max_val)
        
    L = len(max_at_level)
    print(L)
    print(*(max_at_level))

if __name__ == '__main__':
    solve()
