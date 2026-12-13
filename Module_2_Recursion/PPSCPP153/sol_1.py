import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    x = int(input_data[0])
    y = int(input_data[1])
    
    def power(base, exp):
        if exp == 0:
            return 1
        half = power(base, exp // 2)
        if exp % 2 == 0:
            return half * half
        else:
            return half * half * base

    print(power(x, y))

solve()
