class Node:
    def __init__(self, num, state):
        self.num = num
        self.next = None
        self.state = state


class Node2(Node):
    def __init__(self, num):
        super(Node2, self).__init__(num)
        self.next = None


def lianbiao(loop):
    a = loop
    while a.next and a.num:
        a.state = 1
        a = a.next
        if a.state == 1:
            return True


    return False


def follow(loop):
    a = b = loop
    while a and a.next:
        a = a.next
        b = b.next.next
        if a == b:
            return True

    return False


l = Node(1, 0)
x1 = Node(2, 0)
x2 = Node(3, 0)
x3 = Node(4, 0)
x4 = Node(5, 0)
x5 = Node(6, 0)
l.next = x1
x1.next = x2
x2.next = x3
x3.next = x4
x4.next = x5
x5.next = x2
print(follow(l))
