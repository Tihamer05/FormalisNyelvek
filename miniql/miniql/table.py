import csv
from pathlib import Path
from .errors import MiniQLError

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class Table:
    def __init__(self, name, columns, types, rows):
        self.name = name
        self.columns = columns
        self.types = types
        self.rows = rows


def _infer(values):
    for kind, conv in (("int", int), ("float", float)):
        try:
            for v in values:
                conv(v)
            return kind
        except ValueError:
            pass
    return "str"


def load_table(name, line=0, col=0, data_dir=DEFAULT_DATA_DIR):
    csv_path = Path(data_dir) / f"{name}.csv"
    try:
        with open(csv_path, encoding="utf-8", newline="") as f:
            raw = list(csv.DictReader(f))
            columns = list(raw[0].keys()) if raw else []
    except FileNotFoundError:
        raise MiniQLError("Semantic error", f"unknown table '{name}'", line, col)

    types = {c: _infer([r[c] for r in raw]) for c in columns}
    conv = {"int": int, "float": float, "str": str}
    rows = [{c: conv[types[c]](r[c]) for c in columns} for r in raw]
    return Table(name, columns, types, rows)
