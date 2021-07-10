"""Row encoding helpers.

A row is a tuple of python values matching a schema. We need to serialize
rows to bytes (for B-tree leaves and the heap file) and back.

Row layout (very simple, not portable across machines):
    [num_cols: u16][col_kind: u8 each][col_len: u16 if needed][col_bytes ...]

Kinds:
    0 = NULL  (no len, no bytes)
    1 = INTEGER (8-byte signed little-endian, no len)
    2 = TEXT  (u16 length followed by utf-8 bytes)
"""

import struct

from . import types as ty


KIND_NULL = 0
KIND_INT = 1
KIND_TEXT = 2


def encode_row(values, schema):
    parts = [struct.pack("<H", len(values))]
    for v, (_, t) in zip(values, schema.columns):
        if v is None:
            parts.append(struct.pack("<B", KIND_NULL))
        elif t == ty.INTEGER:
            parts.append(struct.pack("<Bq", KIND_INT, int(v)))
        elif t == ty.TEXT:
            data = str(v).encode("utf-8")
            parts.append(struct.pack("<BH", KIND_TEXT, len(data)) + data)
        else:
            raise ValueError("bad type: %s" % t)
    return b"".join(parts)


def decode_row(buf, offset=0):
    """Decode a row starting at offset. Returns (values, new_offset)."""
    n_cols, = struct.unpack_from("<H", buf, offset)
    offset += 2
    out = []
    for _ in range(n_cols):
        kind, = struct.unpack_from("<B", buf, offset)
        offset += 1
        if kind == KIND_NULL:
            out.append(None)
        elif kind == KIND_INT:
            v, = struct.unpack_from("<q", buf, offset)
            offset += 8
            out.append(v)
        elif kind == KIND_TEXT:
            ln, = struct.unpack_from("<H", buf, offset)
            offset += 2
            s = bytes(buf[offset:offset + ln]).decode("utf-8")
            offset += ln
            out.append(s)
        else:
            raise ValueError("unknown kind %d at offset %d" % (kind, offset - 1))
    return out, offset
