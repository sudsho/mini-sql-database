"""SQL value types.

Keep this small. We support a tiny set:
  INTEGER  -> python int
  TEXT     -> python str
  NULL     -> python None
"""

INTEGER = "INTEGER"
TEXT = "TEXT"
NULL = "NULL"

VALID_TYPES = {INTEGER, TEXT}


def python_type(sql_type):
    if sql_type == INTEGER:
        return int
    if sql_type == TEXT:
        return str
    raise ValueError("unknown sql type: %s" % sql_type)


def coerce(value, sql_type):
    """Best-effort coerce a python value to a sql type.

    Returns None if value is None (NULL).
    Raises TypeError for invalid combos.
    """
    if value is None:
        return None
    if sql_type == INTEGER:
        if isinstance(value, bool):
            # bool is a subclass of int, treat True/False as 1/0 here.
            return int(value)
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            return int(value)
        raise TypeError("cannot coerce %r to INTEGER" % (value,))
    if sql_type == TEXT:
        if isinstance(value, str):
            return value
        return str(value)
    raise ValueError("unknown sql type: %s" % sql_type)


def is_null(v):
    return v is None
