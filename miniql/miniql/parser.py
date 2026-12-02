from pathlib import Path
from lark import Lark, Transformer
from lark.exceptions import UnexpectedCharacters, UnexpectedInput, UnexpectedToken
from .errors import MiniQLError
from .nodes import Agg, And, Column, Compare, Not, Or, OrderItem, Select

class ToAST(Transformer):
    def start(self, queries):
        return list(queries)

    def all_columns(self, _):
        return None

    def column_list(self, cols):
        return [
            Column(str(c), c.line, c.column) if not isinstance(c, Agg) else c
            for c in cols
        ]

    def agg(self, items):
        func, arg = items
        return Agg(str(func).lower(), str(arg), func.line, func.column)

    def comparison(self, items):
        name, op, val = items
        if val.type == "NUMBER":
            v = float(val) if "." in val else int(val)
        else:
            v = str(val)[1:-1]
        return Compare(str(name), str(op), v, name.line, name.column)

    def not_op(self, items):
        return Not(items[0])

    def and_cond(self, items):
        return And([i for i in items if not hasattr(i, "type")])

    def condition(self, items):
        return Or([i for i in items if not hasattr(i, "type")])

    def where(self, items):
        return ("where", items[0])

    def order_item(self, items):
        n = items[0]
        desc = len(items) > 1 and str(items[1]).lower() == "desc"
        return OrderItem(str(n), desc, n.line, n.column)

    def order(self, items):
        return ("order", list(items))

    def limit(self, items):
        return ("limit", int(items[0]))

    def query(self, items):
        cols, table, *rest = items
        extra = dict(rest)
        return Select(
            cols,
            str(table),
            extra.get("where"),
            extra.get("order"),
            extra.get("limit"),
            table.line,
            table.column,
        )


_GRAMMAR_PATH = Path(__file__).resolve().parent / "grammar.lark"
_parser = Lark(_GRAMMAR_PATH.read_text(encoding="utf-8"), parser="lalr")


def parse(text):
    try:
        tree = _parser.parse(text)
    except UnexpectedCharacters as e:
        raise MiniQLError(
            "Lexical error",
            f"unexpected character {e.char!r}",
            e.line,
            e.column,
        ) from None
    except UnexpectedToken as e:
        expected = ", ".join(sorted(e.expected)) if e.expected else "valid token"
        raise MiniQLError(
            "Syntax error",
            f"unexpected token {e.token!r} (expected: {expected})",
            e.line,
            e.column,
        ) from None
    except UnexpectedInput as e:
        raise MiniQLError("Syntax error", str(e).splitlines()[0], e.line, e.column) from None

    return ToAST().transform(tree)
