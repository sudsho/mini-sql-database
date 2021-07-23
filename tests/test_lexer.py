from src.lexer import tokenize, LexError
import pytest


def kinds(toks):
    return [t.kind for t in toks]


def values(toks):
    return [t.value for t in toks]


def test_keywords_uppercase():
    toks = tokenize("SELECT FROM WHERE")
    assert kinds(toks) == ["KW_SELECT", "KW_FROM", "KW_WHERE", "EOF"]


def test_keywords_case_insensitive():
    toks = tokenize("select From wHeRe")
    assert kinds(toks) == ["KW_SELECT", "KW_FROM", "KW_WHERE", "EOF"]


def test_idents():
    toks = tokenize("foo bar_baz x1")
    assert kinds(toks) == ["IDENT", "IDENT", "IDENT", "EOF"]
    assert values(toks)[:3] == ["foo", "bar_baz", "x1"]


def test_numbers():
    toks = tokenize("0 1 42 100000")
    assert [t.value for t in toks if t.kind == "NUMBER"] == [0, 1, 42, 100000]


def test_strings():
    toks = tokenize("'hello' 'world'")
    assert [t.value for t in toks if t.kind == "STRING"] == ["hello", "world"]


def test_operators():
    toks = tokenize("= <> < <= > >=")
    assert [t.value for t in toks if t.kind == "OP"] == ["=", "<>", "<", "<=", ">", ">="]


def test_punctuation():
    toks = tokenize("(),; *")
    assert kinds(toks)[:5] == ["LPAREN", "RPAREN", "COMMA", "SEMI", "STAR"]


def test_comment_skipped():
    toks = tokenize("-- a comment\nSELECT")
    assert kinds(toks) == ["KW_SELECT", "EOF"]


def test_unterminated_string_errors():
    with pytest.raises(LexError):
        tokenize("'oops")


def test_full_create():
    sql = "CREATE TABLE t (id INTEGER, name TEXT);"
    toks = tokenize(sql)
    assert kinds(toks) == [
        "KW_CREATE", "KW_TABLE", "IDENT", "LPAREN",
        "IDENT", "KW_INTEGER", "COMMA",
        "IDENT", "KW_TEXT", "RPAREN", "SEMI", "EOF",
    ]
