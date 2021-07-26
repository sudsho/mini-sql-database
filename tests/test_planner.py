from src import planner as p
from src.parser import parse


def test_plan_simple_select():
    stmt = parse("SELECT * FROM t")
    plan = p.plan(stmt)
    # Project(SeqScan(t))
    assert isinstance(plan, p.Project)
    assert isinstance(plan.child, p.SeqScan)


def test_plan_select_with_where():
    stmt = parse("SELECT a FROM t WHERE a > 1")
    plan = p.plan(stmt)
    # Project(Filter(SeqScan))
    assert isinstance(plan, p.Project)
    assert isinstance(plan.child, p.Filter)
    assert isinstance(plan.child.child, p.SeqScan)


def test_plan_select_with_order():
    stmt = parse("SELECT a FROM t ORDER BY a")
    plan = p.plan(stmt)
    # Project(Sort(SeqScan)) -- sort is below project after the refactor
    assert isinstance(plan, p.Project)
    assert isinstance(plan.child, p.Sort)


def test_plan_select_with_limit():
    stmt = parse("SELECT * FROM t LIMIT 5")
    plan = p.plan(stmt)
    # Limit(Project(SeqScan))
    assert isinstance(plan, p.Limit)
    assert plan.n == 5
    assert isinstance(plan.child, p.Project)


def test_plan_select_full():
    stmt = parse("SELECT a FROM t WHERE a > 1 ORDER BY a DESC LIMIT 10")
    plan = p.plan(stmt)
    assert isinstance(plan, p.Limit)
    assert plan.n == 10


def test_plan_passes_through_create():
    stmt = parse("CREATE TABLE t (a INTEGER)")
    plan = p.plan(stmt)
    # CREATE TABLE doesn't get wrapped in any operators.
    assert plan is stmt
