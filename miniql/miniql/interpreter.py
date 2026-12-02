from .nodes import Agg, And, Compare, Not, Or

OPS = {
    "=": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
}


def eval_condition(node, row):
    if isinstance(node, And):
        return all(eval_condition(item, row) for item in node.items)
    if isinstance(node, Or):
        return any(eval_condition(item, row) for item in node.items)
    if isinstance(node, Not):
        return not eval_condition(node.expr, row)
    if isinstance(node, Compare):
        return OPS[node.op](row[node.column], node.value)
    raise ValueError(f"Unknown condition node: {node!r}")


def eval_agg(agg, rows):
    if agg.func == "count":
        return len(rows)
    values = [r[agg.arg] for r in rows]
    if not values:
        return None
    if agg.func == "sum":
        return sum(values)
    if agg.func == "avg":
        return round(sum(values) / len(values), 2)
    if agg.func == "min":
        return min(values)
    if agg.func == "max":
        return max(values)
    raise ValueError(f"Unknown aggregate: {agg.func}")


def execute(select, table):
    # 1. WHERE
    rows = table.rows
    if select.where is not None:
        rows = [r for r in rows if eval_condition(select.where, r)]

    # 2. Aggregacio
    if select.columns and isinstance(select.columns[0], Agg):
        headers = [f"{c.func}({c.arg})" for c in select.columns]
        result_row = [eval_agg(c, rows) for c in select.columns]
        return headers, [result_row]

    # 3. ORDER BY
    if select.order:
        rows = list(rows)
        for item in reversed(select.order):
            rows.sort(key=lambda r, col=item.column: r[col], reverse=item.desc)

    # 4. LIMIT
    if select.limit is not None:
        rows = rows[: select.limit]

    # 5. Projekcio
    if select.columns is None:
        headers = list(table.columns)
    else:
        headers = [c.name for c in select.columns]

    result_rows = [[r[h] for h in headers] for r in rows]
    return headers, result_rows


def format_table(headers, rows):
    if not headers:
        return "(empty table)"
    str_rows = [[str(v) for v in row] for row in rows]
    widths = [
        max([len(h)] + [len(r[i]) for r in str_rows])
        for i, h in enumerate(headers)
    ]
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    lines = [sep, fmt.format(*headers), sep]
    for r in str_rows:
        lines.append(fmt.format(*r))
    lines.append(sep)
    lines.append(f"({len(rows)} row(s))")
    return "\n".join(lines)