import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    n = int(input_data[idx])
    idx += 1
    
    adj = [[] for _ in range(n)]
    
    for _ in range(n - 1):
        u = int(input_data[idx])
        v = int(input_data[idx+1])
        idx += 2
        adj[u].append(v)
        adj[v].append(u)
        
    visited = [False] * n
    leaf_count = 0
    
    stack = [0]
    visited[0] = True
    
    while stack:
        u = stack.pop()
        is_leaf = True
        for i in range(len(adj[u])):
            v = adj[u][i]
            if not visited[v]:
                visited[v] = True
                stack.append(v)
                is_leaf = False
        
        if is_leaf and n > 1:
            leaf_count += 1
        elif is_leaf and n == 1:
            leaf_count = 1
            
    print(leaf_count)

if __name__ == '__main__':
    solve()
