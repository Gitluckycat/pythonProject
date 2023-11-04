import heapq


def dij(s, dis, n, G):
    d = [0 for i in range(n+1)]
    hp = []
    dis[s] = 0
    heapq.heappush(hp, (0, s))
    while hp:
        u = heapq.heappop(hp)[1]
        if d[u]:continue
        d[u] = 1
        for i in range(len(G[u])):
            v, w = G[u][i]
            if d[v]:
                continue
            dis[v] = min(dis[v], dis[u]+w)
            heapq.heappush(hp, (dis[v], v))
