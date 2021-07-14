"""A B-tree index, written from scratch.

This is an in-memory implementation first; we'll persist it to pages later.
The keys are integers (so the tree fits the INTEGER columns we have).
Values are row ids.

The tree is a classic B-tree (NOT a B+ tree). Internal nodes hold keys
and pointers to children, leaves hold (key, value) pairs.
"""


class _Node:
    __slots__ = ("leaf", "keys", "values", "children")

    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys = []
        self.values = []     # only used in leaves
        self.children = []   # only used in internal


class BTree:
    """A simple B-tree.

    `t` is the minimum degree. Each node holds between t-1 and 2t-1 keys
    (root may have fewer).
    """

    def __init__(self, t=4):
        self.t = t
        self.root = _Node(leaf=True)

    # --- search ---------------------------------------------------------
    def search(self, key):
        return self._search(self.root, key)

    def _search(self, node, key):
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and node.keys[i] == key and node.leaf:
            return node.values[i]
        if node.leaf:
            return None
        return self._search(node.children[i], key)

    # --- insert (non-full subtree only for now) -------------------------
    def insert_nonfull(self, key, value):
        """Insert assuming the root is not full. Splits will be added next."""
        self._insert_nonfull(self.root, key, value)

    def _insert_nonfull(self, node, key, value):
        i = len(node.keys) - 1
        if node.leaf:
            # find slot
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            # disallow duplicate keys for now
            if i < len(node.keys) and node.keys[i] == key:
                node.values[i] = value
                return
            node.keys.insert(i, key)
            node.values.insert(i, value)
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            self._insert_nonfull(node.children[i], key, value)
