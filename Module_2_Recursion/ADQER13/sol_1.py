import sys

# Increase recursion depth limit for N up to 10^5
sys.setrecursionlimit(10**6)


def linear_search(arr, x, i=0):
    # Base case 1: Reached end of array without finding x
    if i == len(arr):
        return -1

    # Base case 2: Element found at index i
    if arr[i] == x:
        return i

    # Recursive call to search in the remaining array
    return linear_search(arr, x, i + 1)


# Driver code
if __name__ == "__main__":
    input_data = sys.stdin.read().split()
    if input_data:
        n = int(input_data[0])
        x = int(input_data[1])
        Arr = [int(val) for val in input_data[2 : 2 + n]]

        print(linear_search(Arr, x))
