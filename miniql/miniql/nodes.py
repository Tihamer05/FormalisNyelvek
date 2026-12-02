from dataclasses import dataclass
from typing import Optional, Union


@dataclass
class Column:
    name: str
    line: int = 0
    col: int = 0


@dataclass
class Agg:
    func: str
    arg: str
    line: int = 0
    col: int = 0


@dataclass
class Compare:
    column: str
    op: str
    value: Union[int, float, str]
    line: int = 0
    col: int = 0


@dataclass
class And:
    items: list


@dataclass
class Or:
    items: list


@dataclass
class Not:
    expr: object


@dataclass
class OrderItem:
    column: str
    desc: bool = False
    line: int = 0
    col: int = 0


@dataclass
class Select:
    columns: Optional[list]
    table: str
    where: Optional[object] = None
    order: Optional[list] = None
    limit: Optional[int] = None
    table_line: int = 0
    table_col: int = 0
