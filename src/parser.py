"""Recursive descent parser.

Takes a token list (from lexer.tokenize) and produces AST nodes.

Grammar (rough):
    statement := create | insert | select | update | delete
    create    := CREATE TABLE ident '(' col_def (',' col_def)* ')'
    col_def   := ident TYPE
"""

from . import ast as a
from . import types as ty


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.i = 0

    # --- token helpers ----------------------------------------------------
    def _peek(self, off=0):
        return self.toks[self.i + off]

    def _eat(self, kind, value=None):
        t = self.toks[self.i]
        if t.kind != kind or (value is not None and t.value != value):
            raise ParseError(
                "expected %s%s, got %s(%r) at pos %d"
                % (kind, ("="+repr(value)) if value else "", t.kind, t.value, t.pos)
            )
        self.i += 1
        return t

    def _check(self, kind, value=None):
        t = self.toks[self.i]
        if t.kind != kind:
            return False
        if value is not None and t.value != value:
            return False
        return True

    # --- entrypoint -------------------------------------------------------
    def parse(self):
        t = self._peek()
        if t.kind == "KW_CREATE":
            stmt = self._parse_create()
        elif t.kind == "KW_INSERT":
            stmt = self._parse_insert()
        elif t.kind == "KW_SELECT":
            stmt = self._parse_select()
        else:
            raise ParseError("unsupported statement at pos %d: %s" % (t.pos, t.kind))
        # optional trailing ;
        if self._check("SEMI"):
            self.i += 1
        if not self._check("EOF"):
            raise ParseError("trailing tokens after statement")
        return stmt

    # --- CREATE TABLE -----------------------------------------------------
    def _parse_create(self):
        self._eat("KW_CREATE")
        self._eat("KW_TABLE")
        name_tok = self._eat("IDENT")
        self._eat("LPAREN")
        cols = []
        while True:
            col_name = self._eat("IDENT").value
            t = self._peek()
            if t.kind == "KW_INTEGER":
                self.i += 1
                col_type = ty.INTEGER
            elif t.kind == "KW_TEXT":
                self.i += 1
                col_type = ty.TEXT
            else:
                raise ParseError("expected type, got %s" % t.kind)
            cols.append((col_name, col_type))
            if self._check("COMMA"):
                self.i += 1
                continue
            break
        self._eat("RPAREN")
        return a.CreateTable(name_tok.value, cols)

    # --- INSERT -----------------------------------------------------------
    def _parse_insert(self):
        self._eat("KW_INSERT")
        self._eat("KW_INTO")
        table = self._eat("IDENT").value
        cols = None
        if self._check("LPAREN"):
            self.i += 1
            cols = [self._eat("IDENT").value]
            while self._check("COMMA"):
                self.i += 1
                cols.append(self._eat("IDENT").value)
            self._eat("RPAREN")
        self._eat("KW_VALUES")
        self._eat("LPAREN")
        values = [self._parse_literal()]
        while self._check("COMMA"):
            self.i += 1
            values.append(self._parse_literal())
        self._eat("RPAREN")
        return a.Insert(table, cols, values)

    def _parse_literal(self):
        t = self._peek()
        if t.kind == "NUMBER":
            self.i += 1
            return a.Literal(t.value, ty.INTEGER)
        if t.kind == "STRING":
            self.i += 1
            return a.Literal(t.value, ty.TEXT)
        if t.kind == "KW_NULL":
            self.i += 1
            return a.Literal(None, ty.NULL)
        raise ParseError("expected literal, got %s" % t.kind)

    # --- SELECT -----------------------------------------------------------
    def _parse_select(self):
        self._eat("KW_SELECT")
        columns = self._parse_select_list()
        self._eat("KW_FROM")
        table = self._eat("IDENT").value
        # leave WHERE/ORDER/LIMIT for the next pass
        return a.Select(columns=columns, table=table)

    def _parse_select_list(self):
        if self._check("STAR"):
            self.i += 1
            return ["*"]
        cols = [self._parse_column_ref()]
        while self._check("COMMA"):
            self.i += 1
            cols.append(self._parse_column_ref())
        return cols

    def _parse_column_ref(self):
        # IDENT  or  IDENT.IDENT
        first = self._eat("IDENT").value
        # we don't have a DOT token type yet; placeholder for table.col later
        return a.Column(name=first)


def parse(sql):
    from .lexer import tokenize
    toks = tokenize(sql)
    return Parser(toks).parse()
