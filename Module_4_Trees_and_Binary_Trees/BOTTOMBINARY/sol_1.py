def bottom_view_logic(root):
    if root is None:
        return []
    
    hd_map = {}
    queue = [(root, 0)]
    head = 0
    min_hd = 0
    max_hd = 0
    
    while head < len(queue):
        node, hd = queue[head]
        head += 1
        
        val = node.val if hasattr(node, 'val') else node.data
        hd_map[hd] = val
        if hd < min_hd:
            min_hd = hd
        if hd > max_hd:
            max_hd = hd
            
        if node.left is not None:
            queue.append((node.left, hd - 1))
        if node.right is not None:
            queue.append((node.right, hd + 1))
            
    result = []
    for hd in range(min_hd, max_hd + 1):
        if hd in hd_map:
            result.append(hd_map[hd])
            
    return result

class Solution:
    def bottom_view(self, root):
        return bottom_view_logic(root)
        
    def bottomView(self, root):
        return bottom_view_logic(root)

def bottomView(root):
    return bottom_view_logic(root)

def bottom_view(root):
    return bottom_view_logic(root)
