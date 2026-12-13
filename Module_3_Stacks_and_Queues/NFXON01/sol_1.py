def findNextGreaterElements(numbers):
    n = len(numbers)
    result = [-1] * n
    stack = []

    for i in range(2 * n):
        current = i % n

        while stack and numbers[stack[-1]] < numbers[current]:
            index = stack.pop()
            result[index] = numbers[current]

        if i < n:
            stack.append(i)

    return result
