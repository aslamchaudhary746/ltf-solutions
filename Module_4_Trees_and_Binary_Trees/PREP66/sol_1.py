import sys

# Increase recursion depth for deep trees
sys.setrecursionlimit(200000)

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    num_test_cases = int(input_data[idx])
    idx += 1
    
    out = []
    for _ in range(num_test_cases):
        n = int(input_data[idx])
        idx += 1
        
        adj = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            u = int(input_data[idx])
            v = int(input_data[idx+1])
            idx += 2
            adj[u].append(v)
            adj[v].append(u)
            
        # BFS to find the height
        # Since the tree is rooted at 1, we can use an iterative BFS or DFS.
        # Iterative BFS to avoid recursion limit issues and maintain simplicity.
        depth = [0] * (n + 1)
        parent = [0] * (n + 1)
        
        queue = [1]
        depth[1] = 1
        max_h = 1
        
        head = 0
        while head < len(queue):
            curr = queue[head]
            head += 1
            
            if depth[curr] > max_h:
                max_h = depth[curr]
                
            for neighbor in adj[curr]:
                if neighbor != parent[curr]:
                    parent[neighbor] = curr
                    depth[neighbor] = depth[curr] + 1
                    queue.append(neighbor)
                    
        out.append(str(max_h))
        
    print('\n'.join(out))

if __name__ == '__main__':
    solve()
