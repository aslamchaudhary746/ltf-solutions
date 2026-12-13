def largestRectangleArea(N: int, A: list[int]) -> int:
    stack = []
    max_area = 0
    
    i = 0
    while i < N:
        if not stack or A[stack[-1]] <= A[i]:
            stack.append(i)
            i += 1
        else:
            top_of_stack = stack.pop()
            if not stack:
                width = i
            else:
                width = i - stack[-1] - 1
            area = A[top_of_stack] * width
            if area > max_area:
                max_area = area
                
    while stack:
        top_of_stack = stack.pop()
        if not stack:
            width = N
        else:
            width = N - stack[-1] - 1
        area = A[top_of_stack] * width
        if area > max_area:
            max_area = area
            
    return max_area
