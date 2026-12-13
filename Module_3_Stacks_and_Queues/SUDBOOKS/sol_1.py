import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    Q = int(input_data[0])
    stack = []
    output = []
    
    idx = 1
    for _ in range(Q):
        query_type = int(input_data[idx])
        if query_type == 1:
            N = input_data[idx + 1].decode('utf-8')
            stack.append(N)
            idx += 2
        else:
            if len(stack) > 0:
                output.append(stack.pop())
            else:
                output.append("kuchbhi?")
            idx += 1
            
    sys.stdout.write('\n'.join(output) + '\n')

if __name__ == '__main__':
    solve()
