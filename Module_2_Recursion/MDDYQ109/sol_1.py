import sys

def solve():
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    n = int(input_data[0])
    arr = [int(x) for x in input_data[1:n+1]]
    
    subsets = []
    for i in range(1 << n):
        sub = []
        for j in range(n):
            if (i & (1 << j)):
                sub.append(arr[j])
        subsets.append(sub)
        
    subsets.sort()
    
    for sub in subsets:
        print(*sub)

if __name__ == '__main__':
    solve()
