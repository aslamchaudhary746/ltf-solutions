import sys

# Increase recursion depth for deep/skewed trees
sys.setrecursionlimit(200000)

class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    n = int(input_data[idx])
    idx += 1
    target = int(input_data[idx])
    idx += 1
    
    if n == 1:
        # A single-node tree with node 1
        if target == 1:
            print(1)
        return

    children = {}
    node_set = set()
    edges = []
    
    for _ in range(n - 1):
        p = int(input_data[idx])
        idx += 1
        c = int(input_data[idx])
        idx += 1
        r = input_data[idx].decode('ascii')
        idx += 1
        
        edges.append((p, c, r))
        node_set.add(p)
        node_set.add(c)
        children[c] = p

    root_val = None
    for node in node_set:
        if node not in children:
            root_val = node
            break

    nodes = {v: Node(v) for v in node_set}

    for p, c, r in edges:
        parent_node = nodes[p]
        child_node = nodes[c]
        if r == 'L':
            parent_node.left = child_node
        else:
            parent_node.right = child_node

    root = nodes[root_val]

    result = []
    path = []

    def dfs(curr, current_sum):
        current_sum += curr.val
        path.append(curr.val)

        if curr.left is None and curr.right is None:
            if current_sum == target:
                result.append(list(path))
        else:
            if curr.left is not None:
                dfs(curr.left, current_sum)
            if curr.right is not None:
                dfs(curr.right, current_sum)

        path.pop()

    dfs(root, 0)

    for p in result:
        print(*(p))

if __name__ == '__main__':
    solve()
