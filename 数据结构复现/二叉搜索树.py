class TreeNode:
    def __init__(self, key, val, left=None, right=None, parent=None):
        self.key = key
        self.payload = val
        self.leftchild = left
        self.rightchild = right
        self.parent = parent

    def hasLeftChild(self):
        return self.leftchild

    def hasRightChild(self):
        return self.rightchild

    def isLeftchild(self):
        return self.parent and self.parent.leftchild == self

    def isRightchild(self):
        return self.parent and self.parent.rightchild == self

    def isRoot(self):
        return not self.parent

    def isLeaf(self):
        return not (self.leftchild and self.rightchild)

    def hasanychildren(self):
        return self.leftchild or self.rightchild

    def hasBothchildren(self):
        return self.leftchild and self.rightchild

    def replaceNodeData(self, key, value, lc, rc):
        self.key = key
        self.payload = value
        self.leftchild = lc
        self.rightchild = rc
        if self.hasRightChild():
            self.rightchild.parent = self

        if self.hasLeftChild():
            self.leftchild.parent = self

    def findsuccessor(self):
        suc = None
        if self.hasRightChild():
            suc = self.rightchild.findmin()
        else:
            if self.parent:
                if self.isLeftchild():
                    succ = self.parent
                else:
                    self.parent.rightchild = None  # 这一步是为了找后继节点时，排除节点自身
                    succ = self.parent.findsuccessor()
                    self.parent.rightchild = self

    def findmin(self):
        current = self
        while current.hasLeftChild():
            current = current.leftchild

        return current

    def spliceout(self):
        if self.isLeaf():
            if self.isLeftchild():
                self.parent.leftchild = None
            else:
                self.parent.rightchild = None
        elif self.hasanychildren():
            if self.hasLeftChild():
                if self.isLeftchild():
                    self.parent.leftchild = self.leftchild
                else:
                    self.parent.rightchild = self.leftchild
                self.leftchild.parent = self.parent
            else:
                if self.isLeftchild():
                    self.parent.leftchild = self.rightchild
                else:
                    self.parent.rightchild = self.rightchild
                self.rightchild.parent = self.parent

    def remove(self, currentNode):
        if currentNode.isLeaf():
            if currentNode == currentNode.parent.leftchild:
                currentNode.parent.leftchild = None
            else:
                currentNode.parent.rightchild = None

        elif currentNode.hasBothchildren():
            succ = currentNode.findsuccessor()
            succ.spliceout()
            currentNode.key = succ.key
            currentNode.payload = succ.payload

        else:   # 只有一个子节点
            if currentNode.hasleftchild():
                if currentNode.isleftchild():
                    currentNode.leftchild.parent = currentNode.parent
                    currentNode.parent.leftchild = currentNode.leftchild
                elif currentNode.isrightchild():
                    currentNode.rightchild.parent = currentNode.parent
                    currentNode.parent.rightchild = currentNode.rightchild

                else:
                    currentNode.replaceNodeData(currentNode.leftchild.key, currentNode.leftchild.payload, currentNode.leftchild.leftchild, currentNode.leftchild.rightchild)
            else:
                if currentNode.isrightchild():
                    currentNode.rightchild.parent = currentNode.parent
                    currentNode.parent.rightchild = currentNode.rightchild
                elif currentNode.isrightchild():
                    currentNode.rightchild.parent = currentNode.parent
                    currentNode.parent.rightchild = currentNode.rightchild

                else:
                    currentNode.replaceNodeData(currentNode.rightchild.key, currentNode.rightchild.payload, currentNode.rightchild.leftchild, currentNode.rightchild.rightchild)
class BinarySearchaTree():
    def __init__(self):
        self.root = None
        self.size = 0

    def length(self):
        return self.size

    def __len__(self):
        return self.size

    def __iter__(self):
        return self.root.__iter__()

    def put(self, key, val):
        if self.root:
            self._put(key, val, self.root)
        else:
            self.root = TreeNode(key, val)

        self.size = self.size + 1

    def _put(self, key, val, currentnode):
        if key < currentnode.key:
            if currentnode.hasLeftChild():
                self._put(key, val, currentnode.leftchild)
            else:
                currentnode.leftchild = TreeNode(key, val, parent=currentnode)
        else:
            if currentnode.hasRightChild():
                self._put(key, val, currentnode.rightchild)

            else:
                currentnode.rightchild = TreeNode(key, val, parent=currentnode)

    def __setitem__(self, key, value):
        self.put(key, value)

    def get(self, key):
        if self.root:
            res = self._get(key, self.root)
            if res:
                return res.payload
            else:
                return None

    def _get(self, key, currentNode):
        if not currentNode:
            return None
        elif currentNode.key == key:
            return currentNode
        elif currentNode.key < key:
            return self._get(key, currentNode.leftchild)
        elif currentNode.key > key:
            return self._get(key, currentNode.rightchild)

    def __getitem__(self, item):
        return self.get(item)


    def __contains__(self, item):
        if self._get(item, self.root):
            return True

        else:
            return False

    def delete(self, key):
        if self.size > 1:
            nodeToRemove = self._get(key, self.root)
            if nodeToRemove:
                self.remove(nodeToRemove)
                self.size = self.size - 1
            else:
                raise KeyError('key not in tree')

        elif self.size == 1 and self.root.key == key:
            self.root = None
            self.size = self.size - 1

        else:
            raise KeyError('key not in Tree')

    def __delitem__(self, key):
        self.delete(key)

