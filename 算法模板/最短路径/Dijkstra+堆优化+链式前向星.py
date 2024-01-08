import heapq


def dijkstra(g, s):
    INF = 999999999

    dis = dict((key, INF) for key in g)
    dis[s] = 0
    vis = dict((key, False) for key in g)
    # 堆优化
    q = []
    heapq.heappush(q, [dis[s], s])
    path = dict((key, [s]) for key in g)    # 记录到每个点的路径
    while q:
        d, u = heapq.heappop(q)

        if vis[u] == True:
            continue

        vis[u] = True
        p = path[u].copy()
        for v in g[u]:
            new_dis = dis[u] + float(g[u][v])
            if new_dis < dis[v] and (not vis[v]):
                dis[v] = new_dis
                heapq.heappush(q, [dis[v], v])
                t = p.copy()
                t.append(v)
                path[v] = t

    return dis, path


