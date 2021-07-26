from src import types as ty
from src.catalog import Schema
from src.row import encode_row, decode_row


def s_int_text():
    return Schema("t", [("a", ty.INTEGER), ("b", ty.TEXT)])


def test_round_trip_basic():
    s = s_int_text()
    buf = encode_row([1, "hello"], s)
    out, off = decode_row(buf)
    assert out == [1, "hello"]
    assert off == len(buf)


def test_round_trip_nulls():
    s = s_int_text()
    buf = encode_row([None, "x"], s)
    out, _ = decode_row(buf)
    assert out == [None, "x"]


def test_round_trip_negative_int():
    s = s_int_text()
    buf = encode_row([-12345, ""], s)
    out, _ = decode_row(buf)
    assert out == [-12345, ""]


def test_round_trip_unicode():
    s = s_int_text()
    buf = encode_row([0, "naïve"], s)
    out, _ = decode_row(buf)
    assert out == [0, "naïve"]


def test_round_trip_long_text():
    s = s_int_text()
    big = "a" * 5000
    buf = encode_row([1, big], s)
    out, _ = decode_row(buf)
    assert out == [1, big]


def test_two_rows_back_to_back():
    s = s_int_text()
    a = encode_row([1, "a"], s)
    b = encode_row([2, "b"], s)
    buf = a + b
    r1, off = decode_row(buf, 0)
    r2, _ = decode_row(buf, off)
    assert r1 == [1, "a"]
    assert r2 == [2, "b"]
