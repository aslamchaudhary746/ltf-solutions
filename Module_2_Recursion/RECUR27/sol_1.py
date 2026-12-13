import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    a = int(input_data[0])
    b = int(input_data[1])
    
    def gcd(x, y):
        if y == 0:
            return x
        return gcd(y, x % y)
        
    print(gcd(a, b))

if __name__ == '__main__':
    solve()
