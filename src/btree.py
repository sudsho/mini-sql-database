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
        # find the first slot whose key is >= search key (lower_bound).
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if node.leaf:
            if i < len(node.keys) and node.keys[i] == key:
                return node.values[i]
            return None
        # Internal node: separator i means
        #   children[i]   holds keys < node.keys[i]
        #   children[i+1] holds keys >= node.keys[i]
        # When key == node.keys[i], the key lives in the RIGHT subtree
        # (because leaf splits keep the median in the right half).
        if i < len(node.keys) and node.keys[i] == key:
            i += 1
        return self._search(node.children[i], key)

    # --- insert ---------------------------------------------------------
    def insert(self, key, value):
        r = self.root
        if len(r.keys) == 2 * self.t - 1:
            new_root = _Node(leaf=False)
            new_root.children.append(r)
            self._split_child(new_root, 0)
            self.root = new_root
            self._insert_nonfull(new_root, key, value)
        else:
            self._insert_nonfull(r, key, value)

    def _split_child(self, parent, idx):
        """Split parent.children[idx] which is a full child."""
        t = self.t
        full = parent.children[idx]
        new = _Node(leaf=full.leaf)
        # move the right half of full's keys into `new`.
        # for a leaf we take keys[t..2t-1] -> new; key t-1 stays as separator
        # (this gives leaves a "duplicate" of the median, which is fine for
        # B-tree-with-values-only-in-leaves; for an internal node we promote it)
        if full.leaf:
            new.keys = full.keys[t:]
            new.values = full.values[t:]
            full.keys = full.keys[:t]
            full.values = full.values[:t]
            sep_key = new.keys[0]
        else:
            new.keys = full.keys[t:]
            new.children = full.children[t:]
            sep_key = full.keys[t - 1]
            full.keys = full.keys[:t - 1]
            full.children = full.children[:t]
        parent.keys.insert(idx, sep_key)
        parent.children.insert(idx + 1, new)

    def insert_nonfull(self, key, value):
        """Insert assuming the root is not full. Splits will be added next."""
        self._insert_nonfull(self.root, key, value)

    def _insert_nonfull(self, node, key, value):
        if node.leaf:
            # find first slot >= key (lower bound)
            i = 0
            while i < len(node.keys) and node.keys[i] < key:
                i += 1
            # duplicate -> overwrite
            if i < len(node.keys) and node.keys[i] == key:
                node.values[i] = value
                return
            node.keys.insert(i, key)
            node.values.insert(i, value)
        else:
            i = 0
            while i < len(node.keys) and node.keys[i] < key:
                i += 1
            # If equality, descend right (median lives in right subtree).
            if i < len(node.keys) and node.keys[i] == key:
                i += 1
            child = node.children[i]
            if len(child.keys) == 2 * self.t - 1:
                self._split_child(node, i)
                # after split, decide which side we belong on
                if key > node.keys[i]:
                    i += 1
                elif key == node.keys[i]:
                    # median goes right
                    i += 1
            self._insert_nonfull(node.children[i], key, value)

    # --- range scan -----------------------------------------------------
    def range_scan(self, lo=None, hi=None):
        """Yield (key, value) pairs in [lo, hi]. Either side can be None."""
        for k, v in self._inorder(self.root):
            if lo is not None and k < lo:
                continue
            if hi is not None and k > hi:
                break
            yield k, v

    def _inorder(self, node):
        if node.leaf:
            for k, v in zip(node.keys, node.values):
                yield k, v
            return
        # interleave child traversals with separator keys
        for i in range(len(node.keys)):
            for kv in self._inorder(node.children[i]):
                yield kv
            # NOTE: for our leaf-only-values tree, the separator key is a
            # duplicate of the smallest leaf key in children[i+1], so we
            # don't yield it here; otherwise we'd see duplicates.
        for kv in self._inorder(node.children[-1]):
            yield kv

    # --- delete ---------------------------------------------------------
    def delete(self, key):
        """Delete a key from the tree. Returns True if found, False if not."""
        return self._delete(self.root, key)

    def _delete(self, node, key):
        # First cut, only handles leaf deletes. We'll add merging when keys
        # are exhausted in another commit.
        if node.leaf:
            for i, k in enumerate(node.keys):
                if k == key:
                    del node.keys[i]
                    del node.values[i]
                    return True
            return False
        # internal: descend
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        return self._delete(node.children[i], key)
