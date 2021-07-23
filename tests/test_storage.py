import os
import tempfile

from src.storage import Pager, PageCache, PAGE_SIZE


def _new_path():
    f = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    f.close()
    os.unlink(f.name)
    return f.name


def test_alloc_and_round_trip():
    path = _new_path()
    p = Pager(path)
    p.open()
    pid = p.alloc_page()
    page = p.read_page(pid)
    assert len(page) == PAGE_SIZE
    page[0:4] = b"DEAD"
    p.write_page(pid, page)
    again = p.read_page(pid)
    assert bytes(again[0:4]) == b"DEAD"
    p.close()
    os.unlink(path)


def test_multiple_pages():
    path = _new_path()
    p = Pager(path)
    p.open()
    ids = [p.alloc_page() for _ in range(4)]
    assert ids == [0, 1, 2, 3]
    assert p.num_pages() == 4
    p.close()
    os.unlink(path)


def test_persists_across_open():
    path = _new_path()
    p = Pager(path)
    p.open()
    pid = p.alloc_page()
    page = p.read_page(pid)
    page[0:5] = b"hello"
    p.write_page(pid, page)
    p.close()
    p2 = Pager(path)
    p2.open()
    assert p2.num_pages() == 1
    again = p2.read_page(0)
    assert bytes(again[0:5]) == b"hello"
    p2.close()
    os.unlink(path)


def test_page_cache_lru_evicts():
    path = _new_path()
    p = Pager(path)
    p.open()
    for _ in range(10):
        p.alloc_page()
    cache = PageCache(p, capacity=2)
    cache.get(0)
    cache.get(1)
    cache.get(2)  # should evict 0
    assert 0 not in cache._cache
    assert 1 in cache._cache and 2 in cache._cache
    p.close()
    os.unlink(path)


def test_page_cache_dirty_flush_on_eviction():
    path = _new_path()
    p = Pager(path)
    p.open()
    for _ in range(5):
        p.alloc_page()
    cache = PageCache(p, capacity=1)
    page0 = cache.get(0)
    page0[0:4] = b"AAAA"
    cache.mark_dirty(0)
    # cause eviction
    cache.get(1)
    again = p.read_page(0)
    assert bytes(again[0:4]) == b"AAAA"
    p.close()
    os.unlink(path)
