class Linklist:     # 创建哈希表节点
    class Node:     # 创建节点
        def __init__(self, item=None):
            self.item = item
            self.next = None

    class Linklist_terator:    # 创建迭代器
        def __init__(self, node):
            self.node = node

        def __next__(self):    # 迭代器
            if self.node:
                cur_node = self.node
                self.node = cur_node.next
                return cur_node.item

            else:
                raise StopIteration

        def __iter__(self):  # 循环调用__next__方法
            return self

    def __init__(self):
        self.head = None
        self.tail = None

    def find(self, obj):
        for i in self:
            if i == obj:
                return True
        else:
            return False

    def append(self, obj):
        s = Linklist.Node(obj)
        if not self.head:
            self.head = s
            self.tail = s

        else:
            self.tail.next = s
            self.tail = s

    def __iter__(self):  # 创建迭代器
        return self.Linklist_terator(self.head)

    def __repr__(self):  # 将对象用字符串的方式描述
        return '<<' + ','.join(map(str, self)) + '>>'


class Hash:   # 创建哈希表
    def __init__(self, size=10):
        self.size = size
        self.T = [Linklist() for _ in range(self.size)]

    def h(self, k):    # 自定义的哈希函数
        return k % self.size

    def find(self, k):   # 查找
        i = self.h(k)
        return self.T[i].find(k)

    def insert(self, k):
        i = self.h(k)
        if not self.find(i):
            self.T[i].append(k)
        else:
            print('重复插入')

