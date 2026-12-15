class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

class Solution:
    def construct_binary_tree(self, preorder, inorder):
        inorder_index_map = {}
        for i in range(len(inorder)):
            inorder_index_map[inorder[i]] = i
            
        preorder_index = [0]
        
        def helper(left, right):
            if left > right:
                return None
                
            root_val = preorder[preorder_index[0]]
            preorder_index[0] += 1
            
            root = TreeNode(root_val)
            idx = inorder_index_map[root_val]
            
            root.left = helper(left, idx - 1)
            root.right = helper(idx + 1, right)
            
            return root
            
        return helper(0, len(inorder) - 1)
