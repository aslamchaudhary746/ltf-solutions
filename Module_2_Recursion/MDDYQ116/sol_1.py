def countWays(S):
    if S < 0:
        return 0
    if S == 0:
        return 1
    
    dp = [0] * (S + 1)
    dp[0] = 1
    
    for i in range(1, S + 1):
        if i >= 1:
            dp[i] += dp[i - 1]
        if i >= 2:
            dp[i] += dp[i - 2]
            
    return dp[S]

if __name__ == "__main__":
    S = int(input())
    print(countWays(S))
