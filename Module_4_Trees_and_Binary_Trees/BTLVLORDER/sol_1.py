import sys
from collections import deque

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return

    idx = 0
    total_tokens = len(input_data)

    while idx < total_tokens:
        N = int(input_data[idx])
        idx += 1

        if N == 1:
            print(1)
            continue

        children = set()
        adj = {}

        for _ in range(N - 1):
            p = int(input_data[idx])
            c = int(input_data[idx + 1])
            r = input_data[idx + 2]
            idx += 3

            children.add(c)
            if p not in adj:
                adj[p] = [None, None]

            if r == b'L' or r == b'l':
                adj[p][0] = c
            else:
                adj[p][1] = c

        root = None
        for p in adj:
            if p not in children:
                root = p
                break

        if root is None:
            continue

        queue = deque([root])
        while queue:
            level_size = len(queue)
            current_level = []
            for _ in range(level_size):
                curr = queue.popleft()
                current_level.append(curr)
                if curr in adj:
                    left_child, right_child = adj[curr]
                    if left_child is not None:
                        queue.append(left_child)
                    if right_child is not None:
                        queue.append(right_child)
            print(*(current_level))

if __name__ == '__main__':
    solve()
