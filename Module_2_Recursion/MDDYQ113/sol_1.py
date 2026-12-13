import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    T = int(input_data[idx])
    idx += 1
    
    for t in range(T):
        N = int(input_data[idx])
        idx += 1
        
        A = []
        for i in range(N):
            A.append(int(input_data[idx]))
            idx += 1
            
        A.sort()
        
        permutations = []
        used = [False] * N
        current = []
        
        def backtrack():
            if len(current) == N:
                permutations.append(list(current))
                return
            
            for i in range(N):
                if used[i]:
                    continue
                if i > 0 and A[i] == A[i-1] and not used[i-1]:
                    continue
                
                used[i] = True
                current.append(A[i])
                backtrack()
                current.pop()
                used[i] = False
                
        backtrack()
        
        print(len(permutations))
        for p in permutations:
            print(*(p))

solve()
