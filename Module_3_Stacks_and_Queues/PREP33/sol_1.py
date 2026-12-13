import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    t = int(input_data[0])
    idx = 1
    
    out = []
    for _ in range(t):
        s = input_data[idx].decode('utf-8')
        idx += 1
        
        stack = [-1]
        max_len = 0
        
        for i in range(len(s)):
            if s[i] == '(':
                stack.append(i)
            else:
                stack.pop()
                if not stack:
                    stack.append(i)
                else:
                    max_len = max(max_len, i - stack[-1])
                    
        out.append(str(max_len))
        
    print('\n'.join(out))

if __name__ == '__main__':
    solve()
