def getPascalElement(N, M):
    if M > N - M:
        M = N - M
        
    result = 1
    for i in range(M):
        result = result * (N - i)
        result = result // (i + 1)
        
    return result
