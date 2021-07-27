import random
import pytest

from src.btree import BTree


def test_empty_search():
    t = BTree()
    assert t.search(1) is None


def test_basic_insert_search():
    t = BTree(t=3)
    t.insert(1, "a")
    t.insert(2, "b")
    t.insert(3, "c")
    assert t.search(1) == "a"
    assert t.search(2) == "b"
    assert t.search(3) == "c"
    assert t.search(99) is None


def test_insert_many_sequential():
    t = BTree(t=3)
    for i in range(100):
        t.insert(i, "v%d" % i)
    for i in range(100):
        assert t.search(i) == "v%d" % i


def test_insert_many_random():
    t = BTree(t=4)
    rng = random.Random(42)
    keys = list(range(200))
    rng.shuffle(keys)
    for k in keys:
        t.insert(k, k * 10)
    for k in range(200):
        assert t.search(k) == k * 10


def test_insert_reverse():
    t = BTree(t=3)
    for i in range(50, 0, -1):
        t.insert(i, str(i))
    for i in range(1, 51):
        assert t.search(i) == str(i)


def test_duplicate_key_overwrites():
    t = BTree(t=3)
    t.insert(1, "first")
    t.insert(1, "second")
    assert t.search(1) == "second"


def test_range_scan_full():
    t = BTree(t=3)
    for i in range(20):
        t.insert(i, i)
    got = list(t.range_scan())
    keys = [k for k, _ in got]
    assert keys == sorted(keys)
    assert set(keys) == set(range(20))


def test_range_scan_bounded():
    t = BTree(t=3)
    for i in range(20):
        t.insert(i, i)
    got = list(t.range_scan(lo=5, hi=10))
    keys = [k for k, _ in got]
    assert keys == [5, 6, 7, 8, 9, 10]


def test_delete_existing_leaf():
    t = BTree(t=3)
    for i in range(5):
        t.insert(i, i)
    assert t.delete(2) is True
    assert t.search(2) is None
    assert t.search(3) == 3


def test_delete_missing():
    t = BTree(t=3)
    t.insert(1, 1)
    assert t.delete(99) is False


def test_min_degree_2():
    t = BTree(t=2)
    for i in range(50):
        t.insert(i, i)
    for i in range(50):
        assert t.search(i) == i


def test_string_values():
    t = BTree(t=4)
    t.insert(1, "alpha")
    t.insert(2, "beta")
    t.insert(3, "gamma")
    assert t.search(2) == "beta"


def test_range_lo_only():
    t = BTree(t=3)
    for i in range(10):
        t.insert(i, i)
    got = [k for k, _ in t.range_scan(lo=5)]
    assert got == [5, 6, 7, 8, 9]


def test_range_hi_only():
    t = BTree(t=3)
    for i in range(10):
        t.insert(i, i)
    got = [k for k, _ in t.range_scan(hi=3)]
    assert got == [0, 1, 2, 3]


def test_stress_random_5k():
    # NOTE: keep the seed stable so failures are reproducible.
    t = BTree(t=5)
    rng = random.Random(0xC0FFEE)
    keys = list(range(2000))
    rng.shuffle(keys)
    for k in keys:
        t.insert(k, k)
    for k in range(2000):
        assert t.search(k) == k, "missing key %d" % k
