class Solution:
    def findSubtree(self, root1, root2):
        def isIdentical(r1, r2):
            if not r1 and not r2:
                return True
            if not r1 or not r2:
                return False
            if r1.val != r2.val:
                return False
            return isIdentical(r1.left, r2.left) and isIdentical(r1.right, r2.right)

        if not root2:
            return 1
        if not root1:
            return 0
        
        if isIdentical(root1, root2):
            return 1
            
        return self.findSubtree(root1.left, root2) or self.findSubtree(root1.right, root2)
