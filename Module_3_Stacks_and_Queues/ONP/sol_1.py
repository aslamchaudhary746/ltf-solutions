import sys

def solve():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    t = int(input_data[0].decode('utf-8'))
    idx = 1
    
    precedence = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
    
    out = []
    for _ in range(t):
        expr = input_data[idx].decode('utf-8')
        idx += 1
        
        stack = []
        res = []
        
        for i in range(len(expr)):
            char = expr[i]
            if 'a' <= char <= 'z':
                res.append(char)
            elif char == '(':
                stack.append(char)
            elif char == ')':
                while stack and stack[-1] != '(':
                    res.append(stack.pop())
                if stack and stack[-1] == '(':
                    stack.pop()
            else: # operator
                while (stack and stack[-1] != '(' and 
                       stack[-1] in precedence and 
                       char in precedence and 
                       precedence[stack[-1]] >= precedence[char]):
                    res.append(stack.pop())
                stack.append(char)
                
        while stack:
            res.append(stack.pop())
            
        out.append("".join(res))
        
    print("\n".join(out))

solve()
