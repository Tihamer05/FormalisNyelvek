from .errors import MiniQLError
from .nodes import Agg, And, Compare, Not, Or
from .table import load_table

NUMERIC = ("int", "float")


def check(select):
    table = load_table(select.table, select.table_line, select.table_col)

    def col_type(name, line, col):
        if name not in table.types:
            raise MiniQLError(
                "Semantic error",
                f"unknown column '{name}' in table '{table.name}'",
                line,
                col,
            )
        return table.types[name]

    # 1. select
    has_agg = False
    has_plain = False
    for c in (select.columns or []):
        if isinstance(c, Agg):
            has_agg = True
            if c.arg != "*":
                t = col_type(c.arg, c.line, c.col)
                if c.func in ("sum", "avg") and t not in NUMERIC:
                    raise MiniQLError(
                        "Type error",
                        f"{c.func}() needs a numeric column, but '{c.arg}' is {t}",
                        c.line,
                        c.col,
                    )
            elif c.func != "count":
                raise MiniQLError(
                    "Semantic error",
                    f"{c.func}(*) is not allowed, only count(*)",
                    c.line,
                    c.col,
                )
        else:
            has_plain = True
            col_type(c.name, c.line, c.col)

    if has_agg and has_plain:
        raise MiniQLError(
            "Semantic error",
            "cannot mix aggregate functions and plain columns (no group by)",
            select.table_line,
            select.table_col,
        )

    # 2. where
    def check_cond(node):
        if isinstance(node, (And, Or)):
            for i in node.items:
                check_cond(i)
        elif isinstance(node, Not):
            check_cond(node.expr)
        elif isinstance(node, Compare):
            t = col_type(node.column, node.line, node.col)
            is_num_val = isinstance(node.value, (int, float))
            if (t in NUMERIC) != is_num_val:
                raise MiniQLError(
                    "Type error",
                    f"cannot compare {t} column '{node.column}' with "
                    f"{'number' if is_num_val else 'string'} {node.value!r}",
                    node.line,
                    node.col,
                )
            if t == "str" and node.op not in ("=", "!="):
                raise MiniQLError(
                    "Type error",
                    f"operator '{node.op}' is not allowed on string column '{node.column}'",
                    node.line,
                    node.col,
                )

    if select.where:
        check_cond(select.where)

    # 3. order by
    for o in (select.order or []):
        col_type(o.column, o.line, o.col)

    return table
