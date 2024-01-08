import heapq


class Spot:
    def __init__(self, id, name, x, y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.adjacency_list = []  # 直接路径列表，每个元素都是Path对象

    def add_path(self, destination_id, mode, time, cost, distance):
        path = Path(destination_id, mode, time, cost, distance)
        self.adjacency_list.append(path)
    # 考虑使用堆来维护排序


class Graph:
    def __init__(self):
        self.spots = {}
        self.name_to_id = {}
        self.hash_table = HashTable(200, self)

    def add_spot(self, id, name, x, y):
        self.spots[id] = Spot(id, name, x, y)
        self.name_to_id[name] = id

    def add_path(self, start_id, destination_id, mode, time, cost, distance):
        self.spots[start_id].add_path(destination_id, mode, time, cost, distance)

    def get_path(self, start_id, end_id):
        paths = self.hash_table.get_all_paths(start_id, end_id)
        return paths

    def dijkstra(self, start_id, end_id):
        d = {spot_id: float('inf') for spot_id in self.spots}
        d[start_id] = 0
        q = [(0, start_id)]
        prev = {spot_id: None for spot_id in self.spots}  # 存储到达每个节点的最短路径的前一个节点

        while q:
            current_distance, current_id = heapq.heappop(q)
            if current_id == end_id:
                break  # 找到终点，停止算法

            if current_distance > d[current_id]:
                continue

            for path in self.spots[current_id].adjacency_list:
                distance = path.distance
                new_distance = current_distance + distance
                if new_distance < d[path.to]:
                    d[path.to] = new_distance
                    prev[path.to] = current_id
                    heapq.heappush(q, (new_distance, path.to))

        return d, prev


class Path:
    def __init__(self, to_spot_id, mode, cost, time, distance):
        self.to = to_spot_id       # 终点编号
        self.mode = mode
        self.cost = cost    # 成本
        self.time = time    # 时间
        self.distance = distance    # 距离


class HashTable:
    def __init__(self, size, graph):
        self.size = size
        self.table = [Linklist() for _ in range(self.size)]   # 初始化哈希表，长度为景区个数
        self.graph = graph

    def hash_function(self, key):
        hash_value = 0
        for char in key:
            hash_value = (hash_value * 31 + ord(char)) % self.size

        return hash_value

    def insert(self, start_id, end_id):
        key = f'{start_id} - {end_id}'
        index = self.hash_function(key)
        paths = self.find_paths_to_target(start_id, end_id)
        for path in paths:
            self.table[index].insert_sorted(path)

    def find_paths_to_target(self, start_id, end_id):
        def retrieve_paths(cur_id, path, total_time, total_cost, total_distance):
            path = path + [cur_id]

            if cur_id not in self.graph.spots:
                return []

            # 如果到达终点，则仅返回到达终点的路径
            if cur_id == end_id:
                return [[path, total_time, total_cost, total_distance]]

            paths = []
            for spot in self.graph.spots[cur_id].adjacency_list:
                if spot.to not in path:  # 避免重复访问
                    new_paths = retrieve_paths(spot.to, path, total_time + spot.time, total_cost + spot.cost,
                                               total_distance + spot.distance)
                    paths.extend(new_paths)

            return paths

        return retrieve_paths(start_id, [], 0, 0, 0)

    def get_all_paths(self, start_id, end_id):
        key = f'{start_id} - {end_id}'
        index = self.hash_function(key)
        linklist = self.table[index]

        paths = []
        current = linklist.head

        while current:
            if current.path[0][0] == start_id and current.path[0][-1] == end_id:
                paths.append(current.path)

            current = current.next

        return paths


class Linklist:
    class Node:
        def __init__(self, path=None):
            self.path = path
            self.next = None

    class Linklist_iterator:
        def __init__(self, node):
            self.start_node = node
            self.cur_node = node

        def __next__(self):
            if self.cur_node:
                cur_node = self.cur_node
                self.cur_node = cur_node.next
                return cur_node.path
            else:
                raise StopIteration

        def __iter__(self):
            self.cur_node = self.start_node     # 重置为头结点开始迭代
            return self

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def contains_path(self, new_path):
        current = self.head
        while current:
            if self.compare_paths(current.path, new_path):
                return True
            current = current.next
        return False

    def compare_paths(self, path1, path2):
        # 比较路径的结点ID列表
        if path1[0] != path2[0]:
            return False
        # 比较路径的时间、费用和距离
        if path1[1] != path2[1] or path1[2] != path2[2] or path1[3] != path2[3]:
            return False
        # 如果以上都相同，认为路径相同
        return True

    def insert_sorted(self, path):
        new_path = Linklist.Node(path)

        if self.contains_path(path):
            return  # 如果路径已经存在，则直接返回不插入

        if not self.head or self.is_ordered_before(new_path, self.head):
            new_path.next = self.head
            self.head = new_path
        else:
            current = self.head
            while current.next and not self.is_ordered_before(new_path, current.next):
                current = current.next

            new_path.next = current.next
            current.next = new_path

        self.size += 1

    def is_ordered_before(self, new_node, existing_node):
        path1, total_time1, total_cost1, total_length1 = new_node.path
        path2, total_time2, total_cost2, total_length2 = existing_node.path

        # 比较终点编号
        end_id1 = path1[-1] if path1 else None
        end_id2 = path2[-1] if path2 else None
        if end_id1 != end_id2:
            return end_id1 < end_id2

        # 途经景点个数比较
        elif len(path1) != len(path2):
            return len(path1) < len(path2)

        # 花费时间比较
        elif total_time1 != total_time2:
            return total_time1 < total_time2

        # 费用比较
        elif total_cost1 != total_cost2:
            return total_cost1 < total_cost2

        # 路径长度比较
        else:
            return total_length1 < total_length2

    def __iter__(self):
        return self.Linklist_iterator(self.head)

    def print_linklist(self):
        if self.size == 0:
            print('该链表为空')
        else:
            current = self.head
            while current:
                dic = {'key': current.path}
                print(dic, '->', end=' ')
                current = current.next
            print('None')


