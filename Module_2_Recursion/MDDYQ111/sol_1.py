import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    T = int(input_data[idx])
    idx += 1
    
    out = []
    
    for _ in range(T):
        N = int(input_data[idx])
        B = int(input_data[idx+1])
        idx += 2
        
        A = []
        for i in range(N):
            A.append(int(input_data[idx]))
            idx += 1
            
        A = sorted(list(set(A)))
        
        results = []
        path = []
        
        def backtrack(start_index, current_sum):
            if current_sum == B:
                results.append(list(path))
                return
            if current_sum > B:
                return
            
            for i in range(start_index, len(A)):
                val = A[i]
                if current_sum + val > B:
                    break
                path.append(val)
                backtrack(i, current_sum + val)
                path.pop()
                
        backtrack(0, 0)
        
        out.append(str(len(results)))
        for r in results:
            out.append(" ".join(map(str, r)))
            
    print("\n".join(out))

solve()
