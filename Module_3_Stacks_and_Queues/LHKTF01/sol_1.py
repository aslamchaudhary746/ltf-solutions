def calculateStockSpan(prices):
    n = len(prices)
    span = [0] * n
    stack = []
    
    for i in range(n):
        while len(stack) > 0 and prices[stack[-1]] <= prices[i]:
            stack.pop()
        
        if len(stack) == 0:
            span[i] = i + 1
        else:
            span[i] = i - stack[-1]
            
        stack.append(i)
        
    return span
