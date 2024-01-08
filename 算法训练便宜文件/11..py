class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

class BST:
    def __init__(self, node_list):
        self.root = TreeNode(node_list[0])
        for data in node_list[1:]:
            self.insert(data)

    def insert(self, data):
        flag, n, p = self.search(self.root, self.root, data)
        if not flag:
            new_node = TreeNode(data)
            if data > p.val:
                p.right = new_node

            else:
                p.left = new_node

    def search(self, node, parent, val):
        if node is None:
           return False, node, parent
        if node.val == val:
            return True, node, parent

        if node.val > val:
            return self.search(node.left, node, val)
        else:
            return self.search(node.right, node, val)

    def inOrderTraverse(self, node):
        if node is not None:
            self.inOrderTraverse(node.left)
            print(node.val, end=' ')
            self.inOrderTraverse(node.right)

def getMinnumDifference_1(root: TreeNode) -> int:
    res = []

    def dfs(root):
        if not root:
            return None

        if root.left:
            dfs(root.left)

        res.append(root.val)

        if root.right:
            dfs(root.right)

        return res

    dfs(root)
    res = sorted(res)
    value = int(1e9)
    for x in range(len(res) - 1):
        if value > abs(res[x] - res[x + 1]):
            value = abs(res[x] - res[x + 1])

    return value

def getminDifference_2(root:TreeNode)->int:
    pre = -1
    res = int(1e9)
    def dfs(root):
        nonlocal pre, res
        if not root:
            return
        if root.left:
            dfs(root.left)

        if pre != -1:
            res = min(res, abs(pre-root.val))

        pre = root.val
        if root.right:
            dfs(root.right)

    dfs(root)
    return res


a = list(map(int, input().split()))
bst = BST(a)
ans_1 = getMinnumDifference_1(bst.root)
print('二叉搜索树的中序遍历结果为：')
bst.inOrderTraverse(bst.root)
print('\n树中任意两不同节点值之间的最小差值为(算法1)：')
print(ans_1)
ans_2 = getminDifference_2(bst.root)
print('树中任意两不同节点值之间的最小差值为(算法2)：\n', ans_2)