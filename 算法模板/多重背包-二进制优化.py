N, V = map(int, input().split())
dp = [0]*(V + 1)


# 算法复杂度o（N*Log（S）*V）
for _ in range(N):
    v, w, s = map(int, input().split())
    t = 1
    while s >= t:
        for j in range(V, v*t-1, -1):
            dp[j] = max(dp[j], dp[j-t*v] + t*w)

        s -= t
        t *= 2

    if s:
        for j in range(V, v*s-1, -1):
            dp[j] = max(dp[j], dp[j - s*v] + s*w)

print(dp[-1])