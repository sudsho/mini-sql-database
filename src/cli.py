"""mysqldb> REPL.

Tiny readline-style loop. Reads SQL until ;, evaluates, prints rows.
"""

import sys

from .database import Database


PROMPT = "mysqldb> "
CONT_PROMPT = "      -> "


def _print_table(cols, rows):
    if not cols:
        cols = []
    if not rows:
        # still print the header so the user sees the column shape.
        if cols:
            widths = [max(len(str(c)), 2) for c in cols]
            sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
            head = "|" + "|".join(" " + str(c).ljust(w) + " " for c, w in zip(cols, widths)) + "|"
            print(sep)
            print(head)
            print(sep)
        print("(0 rows)")
        return
    widths = [max(len(str(c)), max(len(str(r[i])) for r in rows)) for i, c in enumerate(cols)]
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    head = "|" + "|".join(" " + str(c).ljust(w) + " " for c, w in zip(cols, widths)) + "|"
    print(sep)
    print(head)
    print(sep)
    for r in rows:
        line = "|" + "|".join(" " + str(v).ljust(w) + " " for v, w in zip(r, widths)) + "|"
        print(line)
    print(sep)
    print("(%d row%s)" % (len(rows), "" if len(rows) == 1 else "s"))


def _run_script(db, path):
    with open(path) as fh:
        text = fh.read()
    # split on ; ; ignore lines starting with --
    statements = []
    cur = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("--"):
            continue
        cur.append(line)
        if ";" in line:
            stmt = "\n".join(cur).strip().rstrip(";").strip()
            if stmt:
                statements.append(stmt)
            cur = []
    for sql in statements:
        try:
            cols, result = db.execute(sql)
        except Exception as e:
            print("error in %r: %s" % (sql.splitlines()[0], e))
            continue
        if cols is None:
            print("ok (%d rows affected)" % result)
        else:
            _print_table(cols, result)


def main(argv=None):
    db = Database()
    if argv:
        for path in argv:
            _run_script(db, path)
        return 0
    print("mini-sql-database v0.1, ctrl-d to exit")
    buf = []
    while True:
        try:
            line = input(PROMPT if not buf else CONT_PROMPT)
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print()
            buf = []
            continue
        if not line.strip() and not buf:
            continue
        buf.append(line)
        if ";" not in line:
            continue
        sql = "\n".join(buf).strip().rstrip(";")
        buf = []
        if not sql:
            continue
        try:
            cols, result = db.execute(sql)
        except Exception as e:
            print("error: %s" % e)
            continue
        if cols is None:
            print("ok (%d rows affected)" % result)
        else:
            _print_table(cols, result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
