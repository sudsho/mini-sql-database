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
        elif t.kind == "KW_UPDATE":
            stmt = self._parse_update()
        elif t.kind == "KW_DELETE":
            stmt = self._parse_delete()
        else:
            raise ParseError("unsupported statement at pos %d: %s" % (t.pos, t.kind))
        # optional trailing ;
        if self._check("SEMI"):
            self.i += 1
        if not self._check("EOF"):
            raise ParseError("trailing tokens after statement")
        return stmt

    # --- CREATE TABLE / CREATE INDEX --------------------------------------
    def _parse_create(self):
        self._eat("KW_CREATE")
        if self._check("KW_INDEX"):
            return self._parse_create_index()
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

    def _parse_create_index(self):
        self._eat("KW_INDEX")
        idx_name = self._eat("IDENT").value
        self._eat("KW_ON")
        table = self._eat("IDENT").value
        self._eat("LPAREN")
        col = self._eat("IDENT").value
        self._eat("RPAREN")
        return a.CreateIndex(idx_name, table, col)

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
        where = None
        if self._check("KW_WHERE"):
            self.i += 1
            where = self._parse_expr()
        order_by = None
        if self._check("KW_ORDER"):
            self.i += 1
            self._eat("KW_BY")
            order_by = self._parse_order_list()
        limit = None
        if self._check("KW_LIMIT"):
            self.i += 1
            n = self._eat("NUMBER").value
            limit = int(n)
        return a.Select(columns=columns, table=table, where=where,
                        order_by=order_by, limit=limit)

    def _parse_order_list(self):
        out = [self._parse_order_item()]
        while self._check("COMMA"):
            self.i += 1
            out.append(self._parse_order_item())
        return out

    def _parse_order_item(self):
        col = self._parse_column_ref()
        direction = "ASC"
        if self._check("KW_ASC"):
            self.i += 1
        elif self._check("KW_DESC"):
            self.i += 1
            direction = "DESC"
        return (col, direction)

    # --- expressions ------------------------------------------------------
    def _parse_expr(self):
        return self._parse_or()

    def _parse_or(self):
        left = self._parse_and()
        while self._check("KW_OR"):
            self.i += 1
            right = self._parse_and()
            left = a.BinaryOp("OR", left, right)
        return left

    def _parse_and(self):
        left = self._parse_compare()
        while self._check("KW_AND"):
            self.i += 1
            right = self._parse_compare()
            left = a.BinaryOp("AND", left, right)
        return left

    def _parse_compare(self):
        left = self._parse_addsub()
        if self._check("OP"):
            op_tok = self._peek()
            if op_tok.value in ("=", "<>", "<", "<=", ">", ">="):
                self.i += 1
                right = self._parse_addsub()
                return a.BinaryOp(op_tok.value, left, right)
        return left

    def _parse_addsub(self):
        left = self._parse_muldiv()
        while self._check("OP") and self._peek().value in ("+", "-"):
            op = self._peek().value
            self.i += 1
            right = self._parse_muldiv()
            left = a.BinaryOp(op, left, right)
        return left

    def _parse_muldiv(self):
        left = self._parse_atom()
        while (self._check("OP") and self._peek().value in ("*", "/")) or self._check("STAR"):
            op = "*" if self._check("STAR") else self._peek().value
            self.i += 1
            right = self._parse_atom()
            left = a.BinaryOp(op, left, right)
        return left

    def _parse_atom(self):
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
        if t.kind == "IDENT":
            self.i += 1
            return a.Column(name=t.value)
        if t.kind == "LPAREN":
            self.i += 1
            inner = self._parse_expr()
            self._eat("RPAREN")
            return inner
        raise ParseError("unexpected token in expression: %s" % t.kind)

    # --- UPDATE / DELETE --------------------------------------------------
    def _parse_update(self):
        self._eat("KW_UPDATE")
        table = self._eat("IDENT").value
        self._eat("KW_SET")
        assigns = [self._parse_assignment()]
        while self._check("COMMA"):
            self.i += 1
            assigns.append(self._parse_assignment())
        where = None
        if self._check("KW_WHERE"):
            self.i += 1
            where = self._parse_expr()
        return a.Update(table, assigns, where)

    def _parse_assignment(self):
        col_name = self._eat("IDENT").value
        op = self._eat("OP")
        if op.value != "=":
            raise ParseError("expected = in assignment, got %s" % op.value)
        expr = self._parse_expr()
        return (a.Column(name=col_name), expr)

    def _parse_delete(self):
        self._eat("KW_DELETE")
        self._eat("KW_FROM")
        table = self._eat("IDENT").value
        where = None
        if self._check("KW_WHERE"):
            self.i += 1
            where = self._parse_expr()
        return a.Delete(table, where)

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
