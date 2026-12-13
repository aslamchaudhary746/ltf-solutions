import sys

def tower_of_hanoi(n, source, destination, auxiliary):
    if n == 1:
        print(f"Move disk 1 from rod {source} to rod {destination}")
        return
    tower_of_hanoi(n - 1, source, auxiliary, destination)
    print(f"Move disk {n} from rod {source} to rod {destination}")
    tower_of_hanoi(n - 1, auxiliary, destination, source)

def solve_tower_of_hanoi(n):
    print(f"Tower of Hanoi solution for {n} disks:")
    tower_of_hanoi(n, 1, 3, 2)
    print(f"Total number of moves: {2**n - 1}")

input_data = sys.stdin.buffer.read().split()
if input_data:
    n = int(input_data[0])
    solve_tower_of_hanoi(n)
