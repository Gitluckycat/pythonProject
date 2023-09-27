import numpy as np
import geatpy as ea
import os


os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
data = {
    'A': {'abv': 0.045, 'cost': 0.32},
    'B': {'abv': 0.037, 'cost': 0.25},
    'C': {'abv': 0.045, 'cost': 0.05},
}

vol = 100
abv = 0.040
C = data.keys()


class MyProblm(ea.Problem):  # 继承Problem父类
    def __init__(self):
        name = 'Bear mix'  # 初始化name（函数名称）
        M = 1  # 初始化M（目标维数）
        maxormins = [1]  # 初始化maxormins（目标最小，最大化表记列表， 1 为最小化该目标， -1为最大化该目标）
        Dim = 3    # 初始化Dim（决策变量维数）
        varTypes = [0] * Dim  # 初始化varTypes（决策变量类型，0表示对应变量是连续的，1表示是离散的）
        lb = [0, 0, 0]  # 决策变量下界
        ub = [100, 100, 100]  # 决策变量上界
        lbin = [1, 1, 1]
        # 决策变量下边界（0表示不包含该变量的下边界，1表示包含），或者写作[1]*3
        ubin = [1, 1, 1]
        # 决策变量上边界（0表示不包含该变量的上边界， 1表示包含）
        # 调用父类构造方法完成实例化
        ea.Problem.__init__(self, name, M, maxormins, Dim, varTypes, lb, ub, lbin, ubin)

    def aimFunc(self, pop):  # 目标函数
        Vars = pop.Phen    # 得到决策变量矩阵

        x = {}   # 用一个字典存储决策变量
        for i, c in zip(range(len(C)), C):
            x[c] = Vars[:, [i]]  # Vars中存储了决策变量，赋值给字典格式的x

        pop.Objv = sum(x[c]*data[c]['cost'] for c in C)   # 计算目标函数值，赋值给pop种群对象的ObjV属性
        print(pop.Objv)
        # 采用可行性法则处理约束
        pop.CV = np.hstack([-sum(x[c] for c in C) + 100,  # 体积约束，即x1 + x2 + x3 >= 100
                            -sum(x[c] * (data[c]['abv'] - abv) for c in C)  # 组成成分约束，即0.005*x1 - 0.003*x2 - 0.004*x3 >= 0.04])
                            ])


'''==实例化问题对象=='''
problem = MyProblm()
'''==种群设置=='''
Encoding = 'RI'
NIND = 100  # 种群规模
Filed = ea.crtfld(Encoding, problem.varTypes, problem.ranges, problem.borders)
# 创建区域描述器
population = ea.Population(Encoding, Filed, NIND)
# 实例化种群对象（此时种群还没有被初始化，仅仅是完成种群对象的实例化）
'''==算法参数设置=='''
myAlgorithm = ea.soea_DE_rand_1_L_templet(problem, population)
# 实例化一个算法模板对象
myAlgorithm.MAXGEN = 500  # 最大进化代数
myAlgorithm.mutOper.F = 0.5  # 差分进化中的参数F
myAlgorithm.recOper.XOVR = 0.7  # 重组概率
'''==调用算法模板进行种群进化=='''   # 执行算法模板
[BestIndi, population] = myAlgorithm.run()
BestIndi.save()   # 最后一代种群的信息保存到文件中

# 输出结果
print('评价次数：%s'% myAlgorithm.evalsNum)
print('时间已过 %s 秒'% myAlgorithm.passTime)
if BestIndi.sizes != 0:
    print("最优的目标函数值为：%s"% BestIndi.ObjV[0][0])
    print('最优的控制变量值为：')
    for i in range(BestIndi.Phen.shape[1]):
        print(BestIndi.Phen[0, i])
    for num in BestIndi.Phen[0, :]:
        print(chr(int(num)), end='')

else:
    print('没找到可行解')