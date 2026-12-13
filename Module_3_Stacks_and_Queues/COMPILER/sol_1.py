import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    T = int(input_data[0])
    idx = 1
    
    out = []
    for _ in range(T):
        s = input_data[idx].decode('utf-8')
        idx += 1
        
        balance = 0
        max_len = 0
        current_len = 0
        
        for i in range(len(s)):
            if s[i] == '<':
                balance += 1
            else:
                balance -= 1
            
            if balance < 0:
                break
            elif balance == 0:
                current_len = i + 1
                max_len = current_len
        
        out.append(str(max_len))
        
    print('\n'.join(out))

if __name__ == '__main__':
    solve()
