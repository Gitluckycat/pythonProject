class Spot:
    def __init__(self, id, name, x, y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.paths = []  # 直接路径列表，每个元素都是Path对象

# class Graph:



class Transportation:
    def __init__(self, mode, time, cost):
        self.mode = mode  # 定义交通模式，如步行，公交车或自驾
        self.time = time  # 选择这种交通，所需的时间
        self.cost = cost  # 费用


class Path:
    def __init__(self, start, end, transportations):
        self.start = start   # 起点编号
        self.end = end       # 终点编号
        self.transportations = transportations  # Transportation对象的列表


class HashTable:
    def __init__(self, size):
        self.size = size
        self.table = [None]*size   # 初始化哈希表，长度为景区个数

    def hash_function(self, key):
        return hash(key) % self.size

    def insert(self, path):
        key = f'{path.start} - {path.end}'
        index = self.hash_function(key)
        new_node = ListNode(path)
        if self.table[index] is None:
            self.table[index] = new_node    # 如果该索引处没有链表，则创建新节点添加到链表的末尾
        else:
            current = self.table[index]
            while current.next is not None:   # 否则遍历链表将新节点添加到链表的末尾
                current = current.next

            current.next = new_node


    def retrieve(self, start_id, end_id):
        key = f'{start_id} - {end_id}'
        index = self.hash_function(key)
        paths = []
        current = self.table[index]

        while current is not None:    # 遍历链表，收集所有具有指定起点和终点的路径
            if current.path.start == start_id  and current.path.end == end_id:
                paths.append(current.path)

            current = current.next

        return paths


class ListNode:
    def __init__(self, path):
        self.path = path  # 路径对象
        self.next = None  # 指向下一个ListNode的指针