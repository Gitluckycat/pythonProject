from pythonds.graphs import Graph
from pythonds.basic import Queue



def buildGraph(wordFile):
    d = {}
    g = Graph()
    wfile = open(wordFile, 'r')
    for line in wfile:
        word = line[: -1]
        for i in range(len(word)):
            bucket = word[:i] + '_' + word[i+1:]
            if bucket in d:
                d[bucket].append(word)
            else:
                d[bucket] = [word]

        for bucket in d.keys():
            for word_1 in d[bucket]:
                for word_2 in d[bucket]:
                    if word_2 != word_1:
                        g.addEdge(word_1, word_2)

    return g


def bfs(g, s):
    s.setDistance(0)
    s.setPred(None)
    vertQueue = Queue()
    vertQueue.enqueue(s)
    while vertQueue:
        u = vertQueue.dequeue()
        for v in u.getConnections():
            if v.getColor() == 'white':
                v.setColor('gray')
                v.setDistance(u.getDistance()+1)
                v.setPred(u)
                vertQueue.enqueue(v)

        u.setColor('black')


def travers(y):
    x = y
    while x.getPred():
        print(x.getPred)
        x = x.getPred

    print(x.getID())
















