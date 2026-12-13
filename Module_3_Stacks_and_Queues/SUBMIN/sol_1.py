import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    N = int(input_data[idx])
    idx += 1
    
    A = []
    for i in range(N):
        A.append(int(input_data[idx]))
        idx += 1
        
    Q = int(input_data[idx])
    idx += 1
    
    queries = []
    for i in range(Q):
        queries.append(int(input_data[idx]))
        idx += 1
        
    # Precalculate minimum for all subarrays
    # Since N <= 50, O(N^2) or O(N^3) is extremely fast.
    sub_mins = []
    for i in range(N):
        current_min = A[i]
        for j in range(i, N):
            if A[j] < current_min:
                current_min = A[j]
            sub_mins.append(current_min)
            
    # For each query, count how many subarrays have min == K
    for q_idx in range(Q):
        K = queries[q_idx]
        count = 0
        for i in range(len(sub_mins)):
            if sub_mins[i] == K:
                count += 1
        print(count)

solve()
