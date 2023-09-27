import random
import operator
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


class city:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def distance(self, city):
        xDis = abs(self.x - city.x)
        yDis = abs(self.y - city.y)
        distance = np.sqrt(xDis**2 + yDis**2)

        return distance

    def __repr__(self):
        return "(" + str(self.x) + "," + str(self.y) + ")"


class Fitness:   # 刻画解的适应度
    def __init__(self, route):
        self.route = route
        self.distance = 0
        self.fitness = 0

    def routeDistance(self):
        if self.distance == 0:
            pathDistance = 0
            for i in range(0, len(self.route)):
                fromcity = self.route[i]
                tocity = None
                # 找到下一个城市的索引
                if i + 1 < len(self.route):
                    tocity = self.route[i + 1]
                else:  # 下一个城市是开始城市
                    tocity = self.route[0]

                pathDistance += fromcity.distance(tocity)
            self.distance = pathDistance

        return self.distance

    # 适应度作为逆序线路距离
    def routeFitness(self):
        if self.fitness == 0:
            self.fitness = 1 / float(self.routeDistance())

        return self.fitness


# 创建初始种群
def createRoute(citylist):
    route = random.sample(citylist, len(citylist))
    return route


# 创建种群（多个初始线路）
def initialPopulation(popsize, citylist):
    population = []
    for i in range(popsize):
        population.append(createRoute(citylist))

    return population


#
def rankRoute(population):
    fitnessResults = {}
    for i in range(0, len(population)):
        fitnessResults[i] = Fitness(population[i]).routeFitness()

    return sorted(fitnessResults.items(), key=operator.itemgetter(1), reverse=True)


# popRanked: 排完名后的线路列表
# elitesize: 保存在elitism中的最好的线路->直接进入下一代，不进行变化
def selection(popRanked, elitesize):

    selectionResults = []
    # 设置轮盘赌轮选择:每个个体相对于总体的适应度用于分配选择概率
    df = pd.DataFrame(np.array(popRanked), columns=["Index", "Fitness"])
    df["cum_sum"] = df.Fitness.cumsum()
    df["cum_prec"] = 100 * df.cum_sum / df.Fitness.sum()

    # elitism保持最好的route
    for i in range(0, elitesize):
        selectionResults.append(popRanked[i][0])

    # 将随机抽取的数字与权重进行比较，选择交配池
    for i in range(0, len(popRanked) - elitesize):
        pick = 100 * random.random()
        for i in range(0, len(popRanked)):
            if pick <= df.iat[i, 3]:
                selectionResults.append(popRanked[i][0])
                break

    return selectionResults


# 建立交配池，从种群中选取选定的个体
def matingPool(population, selectionResults):
    matingPool = []
    for i in range(0, len(selectionResults)):
        index = selectionResults[i]
        matingPool.append(population[index])

    return matingPool


# 交配池的建立后，可以通过“交叉”的过程创造下一代。无约束的可以简单的选择交叉点，但是有时要考虑题目给出的约束条件
def crossover(parent1, parent2):
    child = []
    childP1 = []
    childP2 = []

    geneA = int(random.random() * len(parent1))
    geneB = int(random.random() * len(parent1))

    startGene = min(geneA, geneB)
    endGene = max(geneA, geneB)

    # 随机选择第一个父母字符串的子集
    for i in range(startGene, endGene):
        childP1.append(parent1[i])

    # 不复制来自第一个父母的任何基因
    childP2 = [item for item in parent2 if item not in childP1]

    child = childP1 + childP2
    return child


# 对crossover推广，以创建后代种群
def crossoverPopulation(matingPool, elitesize):
    children = []
    length = len(matingPool) - elitesize
    pool = random.sample(matingPool, len(matingPool))

    # 使用elitism从当前人群中保留最佳路线
    for i in range(0, elitesize):
        children.append(matingPool[i])

    # 使用交叉函数来填充剩下的下一代
    for i in range(0, length):
        child = crossover(pool[i], pool[len(matingPool) - i - 1])
        children.append(child)

    return children


# 考虑指定的规则，使用交换突变。在特定的低概率下，两个城市将在路线上交换位置。对mutate函数之前用creaRoute生成的种群中的一个个个体执行此操作
# individual:每个route
# muatationRate:具体说明基因发生突变的可能性
def mutate(individual, mutationRate):
    for swapped in range(len(individual)):
        if random.random() < mutationRate:
            swapWith = int(random.random() * len(individual))

            city1 = individual[swapped]
            city2 = individual[swapWith]

            individual[swapped] = city2
            individual[swapWith] = city1

    return individual


# 拓展mutate函数在新的种群中进行
def mutatePopulation(population, mutationRate):
    mutatePop = []

    for ind in range(0, len(population)):
        mutateInd = mutate(population[ind], mutationRate)
        mutatePop.append(mutateInd)

    return mutatePop  # 返回发生突变后的种群


# 这是一个产生新一代的完整流程函数。首先，使用rankRoutes（）对当前一代中的路线进行排序；
# 然后，运行选择函数(selection)，确定潜在的父母，该函数允许使用交配池函数（matingpool）创建交配池.最后使用交叉过种群函数创建下一代
# 然后使用突变种群函数（mutatePopulation）对部分个体进行突变
def nextGeneration(currentGen, elitsize, mutationRate):
    """

    :param currentGen: 当前一代中的路线
    :param elitsize: 精英个体的数目
    :param mutationRate: 突变率
    :return:
    """
    popRanked = rankRoute(currentGen)
    selectionResults = selection(popRanked, elitsize)
    matingpool = matingPool(currentGen, selectionResults)
    children = crossoverPopulation(matingpool, elitsize)
    nextGeneration = mutatePopulation(children, mutationRate)


    return nextGeneration


def genetiAlgorithm(population, popSize, elitesize, mutationRate, generations):
    pop = initialPopulation(popSize, population)
    print("Initial distance :" + str(1 / rankRoute(pop)[0][1]))

    for i in range(0, generations):
        pop = nextGeneration(pop, elitesize, mutationRate)
        print("Best distance so far:" + str(1 / rankRoute(pop)[0][1]))

    print("Final distance:" + str(1 / rankRoute(pop)[0][1]))
    bestRouteIndex = rankRoute(pop)[0][0]
    bestRoute = pop[bestRouteIndex]
    return bestRoute


citylist = []

for i in range(0, 20):
    citylist.append(city(x=int(random.random()*200), y=int(random.random()*200)))


genetiAlgorithm(population=citylist,
                popSize=50,
                elitesize=5,
                mutationRate=0.01,
                generations=500)


def genetiAlgorithmPlot(population, popsize, elitesize, mutationRate, generations):
    pop = initialPopulation(popsize,population)
    progress = []
    progress.append(1 / rankRoute(pop)[0][1])

    for i in range(0, generations):
        pop = nextGeneration(pop, elitesize, mutationRate)
        progress.append(1 / rankRoute(pop)[0][1])

    plt.plot(progress)
    plt.ylabel('Distance')
    plt.xlabel('Generation')
    plt.show()


genetiAlgorithmPlot(population=citylist,
                    popsize=50,
                    elitesize=5,
                    mutationRate=0.01,
                    generations=100)
