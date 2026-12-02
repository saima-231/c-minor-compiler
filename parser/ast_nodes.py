
from dataclasses import dataclass, fields, is_dataclass
import json


@dataclass
class Node:
    line: int
    column: int
    end_line: int
    end_column: int


# ---------- Program and functions ----------

@dataclass
class Program(Node):
    externals: list


@dataclass
class Parameter(Node):
    name: str | None


@dataclass
class FunctionDecl(Node):
    return_type: str
    name: str
    params: list


@dataclass
class FunctionDef(Node):
    return_type: str
    name: str
    params: list
    body: object


# ---------- Statements and declarations ----------

@dataclass
class Block(Node):
    items: list


@dataclass
class VarDecl(Node):
    name: str
    initializer: object | None


@dataclass
class ExprStmt(Node):
    expression: object | None


@dataclass
class IfStmt(Node):
    condition: object
    then_branch: object
    else_branch: object | None


@dataclass
class WhileStmt(Node):
    condition: object
    body: object


@dataclass
class ForStmt(Node):
    initializer: object | None
    condition: object | None
    update: object | None
    body: object


@dataclass
class BreakStmt(Node):
    pass


@dataclass
class ContinueStmt(Node):
    pass


@dataclass
class ReturnStmt(Node):
    expression: object | None


# ---------- Expressions ----------

@dataclass
class IntegerLiteral(Node):
    value: int


@dataclass
class Identifier(Node):
    name: str


@dataclass
class CallExpr(Node):
    name: str
    arguments: list


@dataclass
class ParenthesizedExpr(Node):
    expression: object


@dataclass
class UnaryExpr(Node):
    operator: str
    operand: object


@dataclass
class BinaryExpr(Node):
    left: object
    operator: str
    right: object


@dataclass
class AssignmentExpr(Node):
    target: object
    value: object


# ---------- AST display ----------

def node_to_dict(node):
    if isinstance(node, list):
        return [node_to_dict(item) for item in node]

    if is_dataclass(node):
        result = {"node": type(node).__name__}

        for field in fields(node):
            result[field.name] = node_to_dict(
                getattr(node, field.name)
            )

        return result

    return node


def dump_ast(program):
    return json.dumps(
        node_to_dict(program),
        indent=2,
        ensure_ascii=False
    )
