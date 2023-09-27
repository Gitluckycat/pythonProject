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
