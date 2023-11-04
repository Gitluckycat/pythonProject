class Linklist:
    class Node:
        def __init__(self, key=None, item=None):
            self.item = item
            self.key = key
            self.next = None

    class Linklist_iterator:
        def __init__(self, node):
            self.node = node

        def __next__(self):
            if self.node:
                cur_node = self.node
                self.node = cur_node.next
                return {cur_node.key: cur_node.item}
            else:
                raise StopIteration

        def __iter__(self):
            return self

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def find(self, obj):
        for n in self:
            key = list(n.keys())[0]
            if key == obj:
                return True
        else:
            return False

    def append(self, key, value):
        s = Linklist.Node(key, value)
        if not self.head:
            self.head = s
            self.tail = s
        else:
            self.tail.next = s
            self.tail = s

        self.size += 1

    def modify(self, key, value):
        while self.head:
            if self.head.key == key:
                self.head.item = value
                print(f'键值key已经存在，更新{key}的值为{value}')
                break
            else:
                self.head = self.head.next

    def __iter__(self):
        return self.Linklist_iterator(self.head)

    def print_linklist(self):
        if self.size == 0:
            print('该链表为空')
        while self.head:
            dic = {}
            k = self.head.key
            v = self.head.item
            dic['key'] = k
            dic['Data'] = v
            print(dic, '->', end=' ', sep=' ')
            self.head = self.head.next

        print('None')


class Hash:
    def __init__(self, size=11):
        self.size = size
        self.T = [Linklist() for _ in range(self.size)]

    def h(self, k):
        return k % self.size

    def find(self, k):
        i = self.h(k)
        return self.T[i].find(k)

    def insert(self, dic):
        for key in dic.keys():
            i = self.h(key)
            if not self.find(key):
                self.T[i].append(key, dic[key])
            else:
                self.T[i].modify(key, dic[key])


haxi = Hash(11)
for i in range(13):
    haxi.insert({i: 'a'+str(i)})

for i in range(11):
    print(f'当前hash表的第{i}个位置的链表为：')
    Linklist.print_linklist(haxi.T[i])
    print(f'该链表的长度为：{haxi.T[i].size} \n')

for i in range(13):
    haxi.insert({i: 'a'+str(i)})

haxi.insert({1: 'grass'})
Linklist.print_linklist(haxi.T[1])