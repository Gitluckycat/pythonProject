import random
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import LinearRegression

SEED = 2022
random.seed(2022)
np.random.seed(SEED)


data_url = "http://lib.stat.cmu.edu/datasets/boston"
raw_df = pd.read_csv(data_url, sep="\s+", skiprows=22, header=None)
data = np.hstack([raw_df.values[::2, :], raw_df.values[1::2, :2]])
target = raw_df.values[1::2, 2]
X = data
y = target


"""
打印X， y的值，
输出特征名称
print(X)
print(y)
print(features)
"""

est = LinearRegression()
score = -1.0 * cross_val_score(est, X, y, cv=5, scoring="neg_mean_squared_error")
print("CV MSE before feature selection:{:.2f}".format(np.mean(score)))


class GeneticSelector:
    def __init__(self, estimator, n_gen, size, n_best, n_rand, n_children, mutation_rate):
        # 评估器
        self.estimator = estimator
        # 后代数量
        self.n_gen = n_gen
        # 种群中染色体数目
        self.size = size
        # 选择的最佳染色体数目
        self.n_best = n_best
        # 随机选择的染色体数目
        self.n_rand = n_rand
        # 在交叉选择中产生的后代数量
        self.n_children = n_children
        # 染色体突变的概率
        self.mutation_rate = mutation_rate

        if int((self.n_best + self.n_rand) / 2) * self.n_children != self.size:
            raise ValueError('The population size is not stable')


def initilize(self):
    population = []
    #
    for i in range(self.size):
        chromosome = np.ones(self.n_features, dtype=np.bool)
        mask = np.random.rand(len(chromosome)) < 0.3
        chromosome[mask] = False
        population.append(chromosome)

    return population


def fitness(self, population):
    X, y = self.dataset
    scores = []
    for chromosome in population:
        # score是MSE
        score = -1.0 * np.mean(cross_val_score(self.estimator, X[:, chromosome], y, cv=5,
                                               scoring="neg_mean_squared_error"))
        scores.append(score)

    scores, population = np.array(scores), np.array(population)
    inds = np.argsort(scores)

    # 返回一个列表的适应度值和染色体
    return list(scores[inds]), list(population[inds, :])


def select(self, population_sorted):
    population_next = []

    for i in range(self.n_best):
        population_next.append(population_sorted[i])

    for i in range(self.n_rand):
        population_next.append(random.choice(population_sorted))

    random.shuffle(population_next)

    return population_next


def crossover(self, population):
    population_next = []

    for i in range(int(len(population)/2)):
        for j in range(self.n_children):
            chromosome1, chromosome2 = population[i], population[len(population) - i -1]
            child = chromosome1
            mask = np.random.rand(len(child)) > 0.5
            child[mask] = chromosome2[mask]
            population_next.append(child)

    return population_next


def mutate(self, population):
    population_next = []
    for i in range(len(population)):
        chromosome = population[i]
        if random.random() < self.mutation_rate:
            mask = np.random.rand(len(chromosome)) < 0.05
            chromosome[mask] = False
        population_next.append(chromosome)

    return population_next


def generate(self, population):
    # selection, crossover, mutation
    scores_sorted, population_sorted = self.fitness(population)
    population = self.select(population_sorted)
    population = self.crossover(population)
    population = self.mutate(population)
    # History
    self.chromosome_best.append(population_sorted[0])
    self.scores_best.append(scores_sorted[0])
    self.scores_avg.append(np.mean(scores_sorted))

    return population


@classmethod
def fit(self, X, y):

    self.chromosome_best = []
    self.scores_best, self.scores_avg = [], []

    self.dataset = X, y
    self.n_features = X.shape[1]

    population = self.initilize()
    for i in range(self.n_gen):
        population = self.generate(population)

    return self


GeneticSelector.fit = fit

@property
def support_(self):
    return self.chromosome_best[-1]


def plot_scores(self):
    plt.plot(self.scores_best, label='Best')
    plt.plot(self.scores_avg, label='Average')
    plt.legend()
    plt.ylabel('Scores')
    plt.xlabel("Generation")
    plt.show()


GeneticSelector.select = select
GeneticSelector.fitness = fitness
GeneticSelector.initilize = initilize

GeneticSelector.support_ = support_
GeneticSelector.plot_scores = plot_scores
GeneticSelector.generate = generate
GeneticSelector.mutate = mutate


sel = GeneticSelector(estimator=LinearRegression(), n_gen=100, size=200, n_best=40,
                      n_rand=40, n_children=5, mutation_rate=0.05)

sel.fit(X, y)
sel.plot_scores()
score = -1.0 * cross_val_score(est, X[:, sel.support_], y, cv=5, scoring='neg_mean_squared_error')
print('CV MSE after feature selection:{:.2f}'.format(np.mean(score)))
print('Score:', round(sel.scores_best[4], 3))
