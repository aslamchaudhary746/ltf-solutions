import sys


def main():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return

    idx = 0
    num_test_cases = int(input_data[idx])
    idx += 1

    MOD = 1000000007
    out = []

    for _ in range(num_test_cases):
        n = int(input_data[idx])
        idx += 1

        v_vals = [0] * (n + 1)
        for i in range(1, n + 1):
            v_vals[i] = int(input_data[idx])
            idx += 1

        adj = [[] for _ in range(n + 1)]
        for _ in range(n - 1):
            u = int(input_data[idx])
            v = int(input_data[idx + 1])
            idx += 2
            adj[u].append(v)
            adj[v].append(u)

        if n == 1:
            out.append(str(v_vals[1] % MOD))
            continue

        parent = [0] * (n + 1)
        children_count = [0] * (n + 1)
        branch_val = [0] * (n + 1)

        branch_val[1] = v_vals[1] % MOD
        parent[1] = -1

        queue = [1]
        head = 0

        while head < len(queue):
            curr = queue[head]
            head += 1

            for neighbor in adj[curr]:
                if neighbor != parent[curr]:
                    parent[neighbor] = curr
                    children_count[curr] += 1
                    branch_val[neighbor] = (branch_val[curr] * 10 + v_vals[neighbor]) % MOD
                    queue.append(neighbor)

        total_sum = 0
        for node in range(2, n + 1):
            if children_count[node] == 0:
                total_sum = (total_sum + branch_val[node]) % MOD

        out.append(str(total_sum))

    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
