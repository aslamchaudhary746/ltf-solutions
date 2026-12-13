import sys

def uniqueSubsets(multiset):
    multiset = sorted(multiset)
    result = []

    def backtrack(start_index, current_subset):
        result.append(list(current_subset))
        for i in range(start_index, len(multiset)):
            if i > start_index and multiset[i] == multiset[i - 1]:
                continue
            current_subset.append(multiset[i])
            backtrack(i + 1, current_subset)
            current_subset.pop()

    backtrack(0, [])
    return result

unique_subsets = uniqueSubsets

def print_subsets(subsets):
    for subset in subsets:
        print("[" + " ".join(map(str, subset)) + "]")

if __name__ == "__main__":
    input_data = sys.stdin.read().split()
    if input_data:
        idx = 0
        while idx < len(input_data):
            n = int(input_data[idx])
            idx += 1
            multiset = []
            for _ in range(n):
                multiset.append(int(input_data[idx]))
                idx += 1
            result = uniqueSubsets(multiset)
            print_subsets(result)
