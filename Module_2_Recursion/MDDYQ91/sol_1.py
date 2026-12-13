import sys

def fib(n):
    if n <= 0:
        return 0
    if n == 1:
        return 0
    if n == 2:
        return 1
    
    a = 0
    b = 1
    for i in range(3, n + 1):
        c = a + b
        a = b
        b = c
    return b

def main():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    n = int(input_data[0])
    print(fib(n))

if __name__ == '__main__':
    main()
