import sys

def solve():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    
    idx = 0
    T_str = data[idx]
    idx += 1
    T = int(T_str)
    
    results = []
    
    for _ in range(T):
        N = int(data[idx])
        idx += 1
        
        h = []
        for i in range(N):
            h.append(int(data[idx]))
            idx += 1
            
        left_max = [0] * N
        right_max = [0] * N
        
        curr_max = 0
        for i in range(N):
            left_max[i] = curr_max
            if h[i] > curr_max:
                curr_max = h[i]
                
        curr_max = 0
        for i in range(N - 1, -1, -1):
            right_max[i] = curr_max
            if h[i] > curr_max:
                curr_max = h[i]
        
        max_section_water = 0
        
        # A section is bounded by walls where water can be trapped.
        # Water at index i is max(0, min(left_max[i], right_max[i]) - h[i])
        # A 'section' is defined as a contiguous range of indices where water > 0.
        
        current_section_sum = 0
        in_section = False
        
        for i in range(N):
            water_at_i = 0
            limit = left_max[i]
            if right_max[i] < limit:
                limit = right_max[i]
            
            if limit > h[i]:
                water_at_i = limit - h[i]
            
            if water_at_i > 0:
                current_section_sum += water_at_i
                in_section = True
            else:
                if in_section:
                    if current_section_sum > max_section_water:
                        max_section_water = current_section_sum
                    current_section_sum = 0
                    in_section = False
        
        if in_section:
            if current_section_sum > max_section_water:
                max_section_water = current_section_sum
        
        results.append(str(max_section_water))
    
    sys.stdout.write('\n'.join(results) + '\n')

if __name__ == '__main__':
    solve()
