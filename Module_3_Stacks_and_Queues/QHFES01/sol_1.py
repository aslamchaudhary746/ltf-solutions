def sumOfSubarrayRanges(inputArray):
    N = len(inputArray)
    A = inputArray
    
    # Calculate sum of maximums
    left_max = [0] * N
    right_max = [0] * N
    stack = []
    for i in range(N):
        while stack and A[stack[-1]] <= A[i]:
            stack.pop()
        left_max[i] = i - stack[-1] if stack else i + 1
        stack.append(i)
        
    stack = []
    for i in range(N - 1, -1, -1):
        while stack and A[stack[-1]] < A[i]:
            stack.pop()
        right_max[i] = stack[-1] - i if stack else N - i
        stack.append(i)
        
    sum_max = 0
    for i in range(N):
        sum_max += A[i] * left_max[i] * right_max[i]
        
    # Calculate sum of minimums
    left_min = [0] * N
    right_min = [0] * N
    stack = []
    for i in range(N):
        while stack and A[stack[-1]] >= A[i]:
            stack.pop()
        left_min[i] = i - stack[-1] if stack else i + 1
        stack.append(i)
        
    stack = []
    for i in range(N - 1, -1, -1):
        while stack and A[stack[-1]] > A[i]:
            stack.pop()
        right_min[i] = stack[-1] - i if stack else N - i
        stack.append(i)
        
    sum_min = 0
    for i in range(N):
        sum_min += A[i] * left_min[i] * right_min[i]
        
    return sum_max - sum_min
