def uniquePermutations(multiset):
    multiset.sort()
    res = []
    visited = [False] * len(multiset)
    
    def backtrack(path):
        if len(path) == len(multiset):
            res.append(list(path))
            return
        
        for i in range(len(multiset)):
            if visited[i]:
                continue
            if i > 0 and multiset[i] == multiset[i - 1] and not visited[i - 1]:
                continue
            
            visited[i] = True
            path.append(multiset[i])
            backtrack(path)
            path.pop()
            visited[i] = False
            
    backtrack([])
    return res

def printPermutations(permutations):
    for permutation in permutations:
        print("[", end="")
        for i in range(len(permutation)):
            print(permutation[i], end="")
            if i < len(permutation) - 1:
                print(" ", end="")
        print("]")

if __name__ == "__main__":
    n = int(input())
    
    multiset = list(map(int, input().split()))
    
    # Get the unique permutations
    result = uniquePermutations(multiset)
    
    # Print the unique permutations
    printPermutations(result)
