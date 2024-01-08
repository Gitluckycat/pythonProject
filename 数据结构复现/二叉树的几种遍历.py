# 先序遍历（非递归算法）
def preorder_traversal(root):
    stack = []
    cur = root
    while len(stack) != 0 or cur is not None:
        while cur is not None:
            print(cur.val)
            stack.append(cur)
            cur = cur.left

        cur = cur.pop()
        cur = cur.right

# 先序遍历的递归算法
def preorder_traversal_recursion(root):
    if root is None:
        return

    print(root.val)
    preorder_traversal_recursion(root.left)
    preorder_traversal_recursion(root.right)


# 中序遍历的非递归算法
def inorder_traversal(root):
    stack = []
    cur = root
    while len(stack) != 0 or cur is not None:
        while cur is not None:
            stack.append(cur)
            cur = cur.left

        cur = stack.pop()
        print(cur.val)
        cur = cur.right


# 中序遍历的递归算法
def inorder_traversal_recursion(root):
    if root is not None:
        return

    inorder_traversal_recursion(root.left)
    print(root.val)
    inorder_traversal_recursion(root.right)


# 后序遍历的非递归算法
def postorder_traversal(root):
    stack = []
    flags = []  # 0表示从左子树返回，继续访问右节点；1表示从右子树返回，弹出并访问当前节点
    cur = root
    while len(stack) != 0 or  cur is not None:
        while cur is not None:
            stack.append(cur)
            flags.append(0)
            cur = cur.left

        cur = stack.pop()
        flag = flags.pop()

        if flag == 0:
            stack.append(cur)
            flags.append(1)
            cur = cur.right

        else:
            print(cur.val)
            cur = None


def postorder_traversal_recursion(root):
    if root is None:
        return

    postorder_traversal_recursion(root.left)
    postorder_traversal_recursion(root.right)

    print(root.val)


def level_travel(root):
    if root is None:
        return

    queue = [root]
    end = queue[-1]

    level = 1
    print('level' + str(level))
    while len(queue) != 0:
        cur = queue.pop(0)
        print(cur.val)
        if cur.left is not None:
            queue.append(cur.left)

        if cur.right is not None:
            queue.append(cur.right)
