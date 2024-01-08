old = [4000, 201, 11, 45, 11]
new = [0]*len(old)


def discretization(old):    # 数组离散化
    t = list(set(old))
    t.sort()
    for i in range(len(old)):
        new[i] = t.index(old[i]) + 1


discretization(old)
print(new)