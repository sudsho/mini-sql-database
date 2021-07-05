"""File-backed page store.

Pages are fixed-size blocks of bytes on disk. The B-tree keeps logical
pointers (page ids) into this store, and the executor walks rows by
asking storage for pages by id.

For now the page is just a flat bytes blob; the b-tree adds its own
header on top.
"""

import os
import struct


PAGE_SIZE = 4096


class Pager:
    """Read/write fixed-size pages from a file."""

    def __init__(self, path):
        self.path = path
        self._fh = None
        self._num_pages = 0

    def open(self):
        # if not exists, create
        new_file = not os.path.exists(self.path)
        self._fh = open(self.path, "r+b" if not new_file else "w+b")
        self._fh.seek(0, os.SEEK_END)
        size = self._fh.tell()
        self._num_pages = size // PAGE_SIZE

    def close(self):
        if self._fh is not None:
            self._fh.flush()
            self._fh.close()
            self._fh = None

    def num_pages(self):
        return self._num_pages

    def alloc_page(self):
        """Allocate a fresh page, return its id."""
        pid = self._num_pages
        self._num_pages += 1
        # zero-fill the new page
        self._fh.seek(pid * PAGE_SIZE)
        self._fh.write(b"\x00" * PAGE_SIZE)
        self._fh.flush()
        return pid

    def read_page(self, pid):
        if pid >= self._num_pages or pid < 0:
            raise IndexError("bad page id %d" % pid)
        self._fh.seek(pid * PAGE_SIZE)
        return bytearray(self._fh.read(PAGE_SIZE))

    def write_page(self, pid, data):
        if len(data) != PAGE_SIZE:
            raise ValueError("page must be %d bytes, got %d" % (PAGE_SIZE, len(data)))
        if pid >= self._num_pages or pid < 0:
            raise IndexError("bad page id %d" % pid)
        self._fh.seek(pid * PAGE_SIZE)
        self._fh.write(bytes(data))
        self._fh.flush()
