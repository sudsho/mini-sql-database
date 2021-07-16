"""Hand-rolled SQL lexer.

I started with ply but it felt heavy for the subset I want, so this is a
pure-python tokenizer. Goal: a stream of (kind, value) tokens for the parser.

Token kinds:
  KW_<XXX>   keyword (CREATE, TABLE, SELECT, ...)
  IDENT      identifier
  NUMBER     integer literal
  STRING     'quoted' string literal
  OP         operator (+, -, *, /, =, <>, <, <=, >, >=)
  LPAREN/RPAREN/COMMA/STAR/SEMI
  EOF
"""

import string


KEYWORDS = {
    "CREATE", "TABLE", "INDEX", "ON", "INSERT", "INTO", "VALUES",
    "SELECT", "FROM", "WHERE", "AND", "OR", "NOT",
    "ORDER", "BY", "ASC", "DESC", "LIMIT",
    "UPDATE", "SET", "DELETE", "DROP",
    "INTEGER", "TEXT", "NULL",
    "TRUE", "FALSE",
}


class Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind, value, pos):
        self.kind = kind
        self.value = value
        self.pos = pos

    def __repr__(self):
        return "Token(%s, %r)" % (self.kind, self.value)


class LexError(Exception):
    pass


def is_ident_start(ch):
    return ch == "_" or ch in string.ascii_letters


def is_ident_cont(ch):
    return ch == "_" or ch in string.ascii_letters or ch in string.digits


def tokenize(sql):
    """Tokenize a SQL string. Returns a list of Token (with EOF at end)."""
    out = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        # whitespace
        if ch in " \t\r\n":
            i += 1
            continue
        # single-line comment
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            while i < n and sql[i] != "\n":
                i += 1
            continue
        # punctuation
        if ch == "(":
            out.append(Token("LPAREN", "(", i))
            i += 1
            continue
        if ch == ")":
            out.append(Token("RPAREN", ")", i))
            i += 1
            continue
        if ch == ",":
            out.append(Token("COMMA", ",", i))
            i += 1
            continue
        if ch == ";":
            out.append(Token("SEMI", ";", i))
            i += 1
            continue
        if ch == "*":
            out.append(Token("STAR", "*", i))
            i += 1
            continue
        # operators
        if ch in "+-/":
            out.append(Token("OP", ch, i))
            i += 1
            continue
        if ch == "=":
            out.append(Token("OP", "=", i))
            i += 1
            continue
        if ch == "<":
            if i + 1 < n and sql[i + 1] == "=":
                out.append(Token("OP", "<=", i))
                i += 2
            elif i + 1 < n and sql[i + 1] == ">":
                out.append(Token("OP", "<>", i))
                i += 2
            else:
                out.append(Token("OP", "<", i))
                i += 1
            continue
        if ch == ">":
            if i + 1 < n and sql[i + 1] == "=":
                out.append(Token("OP", ">=", i))
                i += 2
            else:
                out.append(Token("OP", ">", i))
                i += 1
            continue
        # number
        if ch.isdigit():
            j = i
            while j < n and sql[j].isdigit():
                j += 1
            out.append(Token("NUMBER", int(sql[i:j]), i))
            i = j
            continue
        # string literal (single quoted)
        if ch == "'":
            j = i + 1
            buf = []
            while j < n and sql[j] != "'":
                buf.append(sql[j])
                j += 1
            if j >= n:
                raise LexError("unterminated string at pos %d" % i)
            out.append(Token("STRING", "".join(buf), i))
            i = j + 1
            continue
        # identifier or keyword
        if is_ident_start(ch):
            j = i
            while j < n and is_ident_cont(sql[j]):
                j += 1
            word = sql[i:j]
            up = word.upper()
            if up in KEYWORDS:
                out.append(Token("KW_" + up, up, i))
            else:
                out.append(Token("IDENT", word, i))
            i = j
            continue
        raise LexError("unexpected char %r at pos %d" % (ch, i))
    out.append(Token("EOF", None, n))
    return out
