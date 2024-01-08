from pythonds.graphs import Graph


def genlegalMoves(x, y, bdSize):
    """生成合法走棋位置"""
    newMoves = []
    moveOffsets = [(-1, -2), (-1, -2), (-2, -1), (-2, -1), (1, -2), (1, 2), (2, -1), (2, 1)]
    for i in moveOffsets:
        newX = x + i[0]
        newY = y + i[1]
        if legalCoord(newX, bdSize) and legalCoord(newY, bdSize):
            newMoves.append(newX, newY)

    return newMoves


def legalCoord(x, bdsize):
    '''确认不会走出棋盘'''
    if x >= 0 and x < bdsize:
        return True
    else:
        return False


def knightGraph(bdsize):
    '''构建走棋关系图'''
    ktGraph = Graph()
    for row in range(bdsize):
        for col in range(bdsize):       # 遍历每个格子
            nodeID = posToNodeId(row, col, bdsize)      # 每个格子都编上号
            newPositions = genlegalMoves(row, col, bdsize)  # 单步合法走棋
            for e in newPositions:      # 对每个位置进行判断
                nid = posToNodeId(e[0], e[1], bdsize)
                ktGraph.addEdge(nodeID, nid)    # 添加边及顶点

    return ktGraph


def posToNodeId(row, col, bdsize):
    return row*bdsize + col


def knightTour(n, path, u, limit):
    '''
    n:层次，即当前已经走了多少步  path:路径，即走过的格子加在path里面  u:当前顶点
    limit:深度搜索，在8x8中被设置为63
    '''
    u.setColor('gray')  # 当前顶点设为灰色，表示正在探索
    path.append(u)      # 当前顶点加入路径
    if n < limit:
        nbrlist = list(u.getConnections())
        i = 0
        done = False
        while i < len(nbrlist) and not done:
            if nbrlist[i].getColor() == 'white':    # 选择白色未经过的顶点深入
                done = knightTour(n+1, path, nbrlist[i], limit)     # 层次加1，递归深入

            i = i + 1

        if not done:        # 都无法完成总深度，回溯，试本层下一个顶点
            path.pop()
            u.setColor('white')

    else:
        done = True

    return done


# 骑士周游算法改进，warnsdorff算法
def orderByAvail(n):
    """
    修改了遍历下一格的次序，将u的合法移动目标棋盘格排序为：具有最少合法移动目标的格子优先搜索
    """
    reslist = []
    for v in n.getConnections():
        if v.getColor() == 'white':
            c = 0
            for w in v.getConnections():
                if w.getColor() == 'white':
                    c = c + 1

            reslist.append((c, v))

    reslist.sort(key=lambda x: x[0])
    return [y[1] for y in reslist]

