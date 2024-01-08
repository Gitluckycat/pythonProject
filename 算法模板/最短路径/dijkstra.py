import heapq
from heapq import *


def dijkstra(graph, start):
    vnum = len(graph)  # 顶点个数
    paths = {}
    cands = [(0, start, start)]
    heapify(cands)   # 转化为小顶堆，便于找到权重最小的边
    count = 0
    while count < vnum and cands is not None:
        print(cands)
        plen, u, vmin = heappop(cands)   # 选出累计路径最短的边
        if paths.get(vmin) is not None:  # 如果已经找到到vmin的最短路径就跳过
            continue
        paths[vmin] = plen  # 存入最短边
        for next_edge in graph[vmin]:
            if not paths.get(next_edge[2]):   # 如果找到vmin的最短路径就跳过
                heappush(cands, (plen + next_edge[0], u, next_edge[2]))

        count += 1

    return paths


def dij(s, dis, n, G):
    d = [0 for i in range(n+1)]
    hp = []
    dis[s] = 0
    heapq.heappush(hp, (0, s))
    while hp:
        u = heapq.heappop(hp)[1]
        if d[u]:
            continue
        d[u] = 1
        for i in range(len(G[u])):
            v, w = G[u][i]
            if d[v]:
                continue
            dis[v] = min(dis[v], dis[u] + w)
            heapq.heappush(hp, (dis[v], v))