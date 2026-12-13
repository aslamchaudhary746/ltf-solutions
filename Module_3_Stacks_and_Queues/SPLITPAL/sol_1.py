import sys

def solve():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    t = int(data[0])
    idx = 1
    out = []
    for _ in range(t):
        n = int(data[idx])
        idx += 1
        arr = []
        for i in range(n):
            arr.append(int(data[idx + i]))
        idx += n
        left = 0
        right = n - 1
        ops = 0
        while left < right:
            if arr[left] == arr[right]:
                left += 1
                right -= 1
            elif arr[left] < arr[right]:
                arr[right] -= arr[left]
                left += 1
                ops += 1
            else:
                arr[left] -= arr[right]
                right -= 1
                ops += 1
        out.append(str(ops))
    if out:
        sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    solve()
