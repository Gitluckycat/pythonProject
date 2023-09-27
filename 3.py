import heapq

def spfa(s):
    dis[s] = 0
    hp = []
    heapq.heappush(hp, s)
    inq = [0] * (n + 1)
    inq[s] = 1
    while hp:
        u = heapq.heappop(hp)
        inq[u] = 0
        if dis[u] == INF:
            continue

        for v, w in e[u]:
            if