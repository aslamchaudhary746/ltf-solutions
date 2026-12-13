import sys

def remove_k_digits(num, k):
    stack = []
    for i in range(len(num)):
        digit = num[i]
        while k > 0 and len(stack) > 0 and stack[-1] > digit:
            stack.pop()
            k -= 1
        stack.append(digit)
    
    if k > 0:
        stack = stack[:-k]
    
    res = "".join(stack).lstrip("0")
    if len(res) == 0:
        return "0"
    return res

if __name__ == "__main__":
    input_data = sys.stdin.buffer.read().split()
    if len(input_data) >= 2:
        n = int(input_data[0])
        k = int(input_data[1])
        num = input_data[2].decode('utf-8')
        print(remove_k_digits(num, k))
