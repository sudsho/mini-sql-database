"""Render a plan tree as an indented textual diagram.

Used by the REPL when the user prefixes a query with EXPLAIN. Helpful
to see whether the planner picked an index, what filter is applied, etc.
"""

from . import planner as p


def explain(plan):
    out = []
    _render(plan, 0, out)
    return "\n".join(out)


def _render(node, depth, out):
    pad = "  " * depth
    if isinstance(node, p.SeqScan):
        out.append("%sSeqScan(%s)" % (pad, node.table))
    elif isinstance(node, p.Filter):
        out.append("%sFilter(%r)" % (pad, node.predicate))
        _render(node.child, depth + 1, out)
    elif isinstance(node, p.Project):
        cols = ",".join(getattr(c, "name", str(c)) for c in node.columns)
        out.append("%sProject(%s)" % (pad, cols))
        _render(node.child, depth + 1, out)
    elif isinstance(node, p.Sort):
        ks = ",".join("%s %s" % (c.name, d) for c, d in node.keys)
        out.append("%sSort(%s)" % (pad, ks))
        _render(node.child, depth + 1, out)
    elif isinstance(node, p.Limit):
        out.append("%sLimit(%d)" % (pad, node.n))
        _render(node.child, depth + 1, out)
    else:
        out.append("%s%r" % (pad, node))
