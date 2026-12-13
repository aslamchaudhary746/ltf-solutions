# cook your dish here
from collections import deque

def findMostPopularFriend(graph, n):
    best_friend = 1
    best_average = float('inf')

    for start in range(1, n + 1):

        distance = [-1] * (n + 1)
        queue = deque()

        distance[start] = 0
        queue.append(start)

        total_distance = 0

        # BFS traversal
        while queue:
            current = queue.popleft()

            for friend in graph[current]:
                if distance[friend] == -1:
                    distance[friend] = distance[current] + 1
                    total_distance += distance[friend]
                    queue.append(friend)

        average = total_distance / n

        if average < best_average:
            best_average = average
            best_friend = start

    return best_friend, best_average


# Standard input
t = int(input())

for _ in range(t):
    n = int(input())

    graph = [[] for _ in range(n + 1)]

    for i in range(1, n + 1):
        friends = list(map(int, input().split()))
        graph[i] = friends

    friend, average = findMostPopularFriend(graph, n)

    print(friend, format(average, '.6f'))
