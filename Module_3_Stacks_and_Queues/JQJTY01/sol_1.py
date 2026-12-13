def calculateSumOfSubarrayMinimums(inputArray):
    MOD = 10**9 + 7
    n = len(inputArray)

    stack = []
    left = [0] * n
    right = [0] * n

    # Previous smaller element
    for i in range(n):
        while stack and inputArray[stack[-1]] >= inputArray[i]:
            stack.pop()

        if stack:
            left[i] = i - stack[-1]
        else:
            left[i] = i + 1

        stack.append(i)

    stack = []

    # Next smaller element
    for i in range(n - 1, -1, -1):
        while stack and inputArray[stack[-1]] > inputArray[i]:
            stack.pop()

        if stack:
            right[i] = stack[-1] - i
        else:
            right[i] = n - i

        stack.append(i)

    answer = 0

    for i in range(n):
        answer = (answer + inputArray[i] * left[i] * right[i]) % MOD

    return answer
