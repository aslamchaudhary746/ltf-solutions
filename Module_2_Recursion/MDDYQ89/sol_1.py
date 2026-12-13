def Factorial(n):
    if n == 0 or n == 1:
        return 1
    res = 1
    for i in range(2, n + 1):
        res *= i
    return res

import sys

def main():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    n = int(input_data[0])
    print(Factorial(n))

if __name__ == '__main__':
    main()
