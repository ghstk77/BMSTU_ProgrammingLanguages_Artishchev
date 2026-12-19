from dataclasses import dataclass


@dataclass(frozen=True)
class Number:
    value: int | float


@dataclass(frozen=True)
class Text:
    value: str


@dataclass(frozen=True)
class Variable:
    name: str


@dataclass(frozen=True)
class BinOp:
    op: str
    left: object
    right: object


@dataclass(frozen=True)
class UnaryOp:
    op: str
    operand: object


@dataclass(frozen=True)
class Program:
    name: str
    body: list


@dataclass(frozen=True)
class Declaration:
    name: str
    type_name: str
    value: object = None


@dataclass(frozen=True)
class Assign:
    name: str
    op: str
    value: object


@dataclass(frozen=True)
class If:
    condition: object
    then: list
    otherwise: list


@dataclass(frozen=True)
class While:
    condition: object
    body: list


@dataclass(frozen=True)
class Print:
    values: list


@dataclass(frozen=True)
class Return:
    value: object = None


@dataclass(frozen=True)
class Block:
    body: list
