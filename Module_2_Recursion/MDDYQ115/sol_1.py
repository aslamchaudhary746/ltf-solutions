import sys

def wordSearch(board, word):
    word = word.strip()
    if not word:
        return True
    
    R = len(board)
    C = len(board[0])
    
    board_counts = {}
    for r in range(R):
        for c in range(C):
            ch = board[r][c]
            board_counts[ch] = board_counts.get(ch, 0) + 1
            
    word_counts = {}
    for ch in word:
        word_counts[ch] = word_counts.get(ch, 0) + 1
        
    for ch, count in word_counts.items():
        if board_counts.get(ch, 0) < count:
            return False
            
    if board_counts.get(word[0], 0) > board_counts.get(word[-1], 0):
        word = word[::-1]
        
    visited = [[False] * C for _ in range(R)]
    
    def dfs(r, c, idx):
        if idx == len(word):
            return True
        if r < 0 or r >= R or c < 0 or c >= C:
            return False
        if visited[r][c] or board[r][c] != word[idx]:
            return False
        if idx == len(word) - 1:
            return True
            
        visited[r][c] = True
        if (dfs(r + 1, c, idx + 1) or
            dfs(r - 1, c, idx + 1) or
            dfs(r, c + 1, idx + 1) or
            dfs(r, c - 1, idx + 1)):
            return True
        visited[r][c] = False
        return False

    for r in range(R):
        for c in range(C):
            if board[r][c] == word[0]:
                if dfs(r, c, 0):
                    return True
    return False

if __name__ == "__main__":
    input_data = sys.stdin.read().split()
    if input_data:
        R = int(input_data[0])
        C = int(input_data[1])
        idx = 2
        board = []
        for i in range(R):
            row = []
            for j in range(C):
                row.append(input_data[idx])
                idx += 1
            board.append(row)
        word = input_data[idx]
        print("true" if wordSearch(board, word) else "false")
