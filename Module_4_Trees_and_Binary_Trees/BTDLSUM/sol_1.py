import sys

sys.setrecursionlimit(200000)

class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None

class Solution:
    def deepestLeavesSum(self, root: Node) -> int:
        if not root:
            return 0
        
        max_depth = -1
        total_sum = 0
        
        stack = [(root, 0)]
        while stack:
            node, depth = stack.pop()
            if not node.left and not node.right:
                if depth > max_depth:
                    max_depth = depth
                    total_sum = node.val
                elif depth == max_depth:
                    total_sum += node.val
            else:
                if node.right:
                    stack.append((node.right, depth + 1))
                if node.left:
                    stack.append((node.left, depth + 1))
                    
        return total_sum
