class Solution:
    def hasPathSum(self, root, K):
        if root is None:
            return False
        
        root_val = getattr(root, 'data', getattr(root, 'val', 0))
        stack = [(root, root_val)]
        
        while len(stack) > 0:
            node, current_sum = stack.pop()
            
            if node.left is None and node.right is None:
                if current_sum == K:
                    return True
            
            if node.right is not None:
                r_val = getattr(node.right, 'data', getattr(node.right, 'val', 0))
                stack.append((node.right, current_sum + r_val))
            
            if node.left is not None:
                l_val = getattr(node.left, 'data', getattr(node.left, 'val', 0))
                stack.append((node.left, current_sum + l_val))
                
        return False

def hasPathSum(root, K):
    return Solution().hasPathSum(root, K)
