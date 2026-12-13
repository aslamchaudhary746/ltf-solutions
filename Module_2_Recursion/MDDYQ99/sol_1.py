import sys

def find_unique_recursive(arr, index=0, unique_set=None):
    if unique_set is None:
        unique_set = []
    
    if index >= len(arr):
        return unique_set
    
    current_element = arr[index]
    found = False
    
    i = 0
    while i < len(unique_set):
        if unique_set[i] == current_element:
            found = True
            break
        i += 1
        
    if not found:
        unique_set.append(current_element)
        
    return find_unique_recursive(arr, index + 1, unique_set)

def main():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    
    idx = 0
    t = int(input_data[idx])
    idx += 1
    
    for _ in range(t):
        n = int(input_data[idx])
        idx += 1
        
        arr = []
        for _ in range(n):
            arr.append(int(input_data[idx]))
            idx += 1
            
        unique_elements = find_unique_recursive(arr, 0, None)
        print(*(unique_elements))

if __name__ == '__main__':
    main()
