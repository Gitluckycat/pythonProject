def floyd(g, p):
    n = len(g)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if g[i][k] + g[k][j] < g[i][j]:
                    g[i][j] = g[i][k] + g[k][j]
                    p[i][j] = p[k][j]