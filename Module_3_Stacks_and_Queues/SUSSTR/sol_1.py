import sys
from collections import deque

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return

    num_test_cases = int(input_data[0])
    idx = 1
    results = []

    for _ in range(num_test_cases):
        length = int(input_data[idx])
        s = input_data[idx + 1].decode('ascii')
        idx += 2

        left = 0
        right = length - 1
        result_deque = deque()
        is_alice_turn = True

        while left <= right:
            if is_alice_turn:
                char = s[left]
                left += 1
                if char == '0':
                    result_deque.appendleft(char)
                else:
                    result_deque.append(char)
            else:
                char = s[right]
                right -= 1
                if char == '1':
                    result_deque.appendleft(char)
                else:
                    result_deque.append(char)
            is_alice_turn = not is_alice_turn

        results.append("".join(result_deque))

    sys.stdout.write("\n".join(results) + "\n")

if __name__ == '__main__':
    solve()
