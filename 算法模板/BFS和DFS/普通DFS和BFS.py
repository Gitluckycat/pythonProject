# 图的深度优先和广度优先遍历
def DFS(g, s):  # 深度优先遍历，基于栈
    stack = [s]
    data = [s]     # 记录已经遍历过的点
    while stack:
        n = stack.pop()     # 取出栈中最后一个元素并删掉
        nodes = g[n]
        for i in nodes[::-1]:
            if i not in data:
                stack.append(i)
                data.append(i)

        print(n, end=' ')


def BFS(g, q):
    queue = [q]
    data = [q]
    while queue:
        n = queue.pop()
        nodes = g[n]
        for j in nodes:
            if j not in data:
                queue.append(j)
                data.append(j)
        print(n)
graph={
        '1':['2','3'],
        '2':['4','5'],
        '3':['6','7'],
        '4':['8'],
        '5':['8'],
        '6':['7'],
        '7':[],
        '8':[],
        }
print("深度优先遍历:")
DFS(graph,'1') #结果为1,2,4,8,5,3,6,7
