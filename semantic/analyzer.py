
from dataclasses import dataclass, field

from parser.ast_nodes import (
    Program,
    FunctionDecl,
    FunctionDef,
    Block,
    VarDecl,
    ExprStmt,
    IfStmt,
    WhileStmt,
    ForStmt,
    BreakStmt,
    ContinueStmt,
    ReturnStmt,
    IntegerLiteral,
    Identifier,
    CallExpr,
    ParenthesizedExpr,
    UnaryExpr,
    BinaryExpr,
    AssignmentExpr,
)

from semantic.symbol_table import SymbolTable, Symbol, SymbolTableError


class SemanticError(Exception):
    def __init__(
        self,
        message,
        line,
        column,
        filename="<input>",
        code="TYPE_ERROR",
    ):
        self.message = message
        self.line = line
        self.column = column
        self.filename = filename
        self.code = code
        self.severity = "ERROR"

        super().__init__(str(self))

    def __str__(self):
        return (
            f"ERROR [{self.code}] "
            f"{self.filename}:{self.line}:{self.column}: "
            f"{self.message}"
        )


@dataclass
class SemanticResult:
    symbol_table: SymbolTable
    expression_types: dict = field(default_factory=dict)
    expression_lvalues: dict = field(default_factory=dict)
    resolved_symbols: dict = field(default_factory=dict)

    def get_type(self, node):
        return self.expression_types.get(id(node))

    def is_lvalue(self, node):
        return self.expression_lvalues.get(id(node), False)

    def get_symbol(self, node):
        return self.resolved_symbols.get(id(node))


class SemanticAnalyzer:
    def __init__(self, filename="<input>"):
        self.filename = filename
        self.symbol_table = SymbolTable()

        self.expression_types = {}
        self.expression_lvalues = {}
        self.resolved_symbols = {}

        self.current_function = None
        self.loop_depth = 0

    def error(self, node, message, code="TYPE_ERROR"):
        raise SemanticError(
            message=message,
            line=node.line,
            column=node.column,
            filename=self.filename,
            code=code,
        )

    def define_symbol(self, node, **kwargs):
        try:
            return self.symbol_table.define(
                line=node.line,
                column=node.column,
                declaration_node=node,
                **kwargs,
            )
        except SymbolTableError as exc:
            self.error(node, str(exc), "NAME_ERROR")

    def analyze(self, program):
        if not isinstance(program, Program):
            raise TypeError("analyze() expects a Program node.")

        # Process declarations and definitions in source order.
        for external in program.externals:
            if isinstance(external, FunctionDecl):
                self._register_function(external, is_definition=False)

            elif isinstance(external, FunctionDef):
                symbol = self._register_function(
                    external,
                    is_definition=True,
                )
                self._analyze_function(external, symbol)

            else:
                self.error(
                    external,
                    "Unsupported external declaration.",
                    "UNSUPPORTED_FEATURE",
                )

        # Every declared function must have one definition.
        for symbol in self.symbol_table.global_scope.symbols.values():
            if symbol.kind == "function" and not symbol.defined:
                node = symbol.declaration_node
                self.error(
                    node,
                    f"Function '{symbol.name}' is declared "
                    "but never defined.",
                    "NAME_ERROR",
                )

        # Exactly one compatible int main(void) definition is required.
        main_symbol = self.symbol_table.lookup_global("main")

        if (
            main_symbol is None
            or main_symbol.kind != "function"
            or not main_symbol.defined
            or main_symbol.type != "int"
            or len(main_symbol.parameters) != 0
        ):
            node = program
            self.error(
                node,
                "Program must contain exactly one "
                "definition of 'int main(void)'.",
                "RETURN_ERROR",
            )

        return SemanticResult(
            symbol_table=self.symbol_table,
            expression_types=self.expression_types,
            expression_lvalues=self.expression_lvalues,
            resolved_symbols=self.resolved_symbols,
        )

    def _register_function(self, node, is_definition):
        name = node.name
        return_type = node.return_type
        parameters = tuple("int" for _ in node.params)

        if return_type not in ("int", "void"):
            self.error(
                node,
                f"Unsupported return type '{return_type}'.",
                "TYPE_ERROR",
            )

        if len(parameters) > 6:
            self.error(
                node,
                "A function cannot have more than 6 parameters.",
                "CALL_ERROR",
            )

        existing = self.symbol_table.lookup_global(name)

        if existing is not None:
            if existing.kind != "function":
                self.error(
                    node,
                    f"'{name}' is already declared as a non-function.",
                    "NAME_ERROR",
                )

            if (
                existing.type != return_type
                or existing.parameters != parameters
            ):
                self.error(
                    node,
                    f"Incompatible declaration of function '{name}'.",
                    "TYPE_ERROR",
                )

            if is_definition and existing.defined:
                self.error(
                    node,
                    f"Function '{name}' has more than one definition.",
                    "NAME_ERROR",
                )

            if is_definition:
                existing.defined = True
                existing.definition_node = node

            return existing

        symbol = self.symbol_table.define(
            name=name,
            kind="function",
            type=return_type,
            line=node.line,
            column=node.column,
            parameters=parameters,
            defined=is_definition,
            declaration_node=node,
            definition_node=node if is_definition else None,
        )

        return symbol

    def _analyze_function(self, node, function_symbol):
        previous_function = self.current_function
        self.current_function = function_symbol

        function_scope = self.symbol_table.enter_scope(
            f"function {node.name}"
        )

        try:
            for parameter in node.params:
                if not parameter.name:
                    self.error(
                        parameter,
                        "Function definition parameters must have names.",
                        "NAME_ERROR",
                    )

                symbol = self.define_symbol(
                    parameter,
                    name=parameter.name,
                    kind="parameter",
                    type="int",
                )

                self.resolved_symbols[id(parameter)] = symbol

            # Parameters and the outermost function block share one scope.
            self._analyze_block(node.body, create_scope=False)

            # An int function must end with an explicit top-level return.
            if node.return_type == "int":
                items = node.body.items

                if (
                    not items
                    or not isinstance(items[-1], ReturnStmt)
                    or items[-1].expression is None
                ):
                    self.error(
                        node.body,
                        f"Int function '{node.name}' must end "
                        "with an explicit return expression.",
                        "RETURN_ERROR",
                    )

        finally:
            self.symbol_table.exit_scope()
            self.current_function = previous_function

    def _analyze_block(self, node, create_scope=True):
        if create_scope:
            self.symbol_table.enter_scope("block")

        try:
            for item in node.items:
                self._analyze_statement(item)
        finally:
            if create_scope:
                self.symbol_table.exit_scope()

    def _analyze_statement(self, node):
        if isinstance(node, Block):
            self._analyze_block(node)
            return

        if isinstance(node, VarDecl):
            self._analyze_variable_declaration(node)
            return

        if isinstance(node, ExprStmt):
            if node.expression is not None:
                self._analyze_expression(node.expression)
            return

        if isinstance(node, IfStmt):
            condition_type = self._analyze_expression(node.condition)

            self._require_int(
                node.condition,
                condition_type,
                "If condition",
            )

            self._analyze_statement(node.then_branch)

            if node.else_branch is not None:
                self._analyze_statement(node.else_branch)

            return

        if isinstance(node, WhileStmt):
            condition_type = self._analyze_expression(node.condition)

            self._require_int(
                node.condition,
                condition_type,
                "While condition",
            )

            self.loop_depth += 1
            try:
                self._analyze_statement(node.body)
            finally:
                self.loop_depth -= 1

            return

        if isinstance(node, ForStmt):
            self.symbol_table.enter_scope("for")

            try:
                if isinstance(node.initializer, VarDecl):
                    self._analyze_variable_declaration(
                        node.initializer
                    )
                elif node.initializer is not None:
                    self._analyze_expression(node.initializer)

                if node.condition is not None:
                    condition_type = self._analyze_expression(
                        node.condition
                    )
                    self._require_int(
                        node.condition,
                        condition_type,
                        "For condition",
                    )

                if node.update is not None:
                    self._analyze_expression(node.update)

                self.loop_depth += 1
                try:
                    self._analyze_statement(node.body)
                finally:
                    self.loop_depth -= 1

            finally:
                self.symbol_table.exit_scope()

            return

        if isinstance(node, BreakStmt):
            if self.loop_depth == 0:
                self.error(
                    node,
                    "'break' can only be used inside a loop.",
                    "CONTROL_FLOW_ERROR",
                )
            return

        if isinstance(node, ContinueStmt):
            if self.loop_depth == 0:
                self.error(
                    node,
                    "'continue' can only be used inside a loop.",
                    "CONTROL_FLOW_ERROR",
                )
            return

        if isinstance(node, ReturnStmt):
            self._analyze_return(node)
            return

        self.error(
            node,
            "Unsupported statement.",
            "UNSUPPORTED_FEATURE",
        )

    def _analyze_variable_declaration(self, node):
        symbol = self.define_symbol(
            node,
            name=node.name,
            kind="variable",
            type="int",
        )

        self.resolved_symbols[id(node)] = symbol

        if node.initializer is not None:
            initializer_type = self._analyze_expression(
                node.initializer
            )

            self._require_int(
                node.initializer,
                initializer_type,
                "Variable initializer",
            )

    def _analyze_return(self, node):
        expected_type = self.current_function.type

        if expected_type == "void":
            if node.expression is not None:
                self.error(
                    node,
                    "Void function cannot return a value.",
                    "RETURN_ERROR",
                )
            return

        if node.expression is None:
            self.error(
                node,
                "Int function must return an integer expression.",
                "RETURN_ERROR",
            )

        actual_type = self._analyze_expression(node.expression)

        self._require_int(
            node.expression,
            actual_type,
            "Return expression",
            code="RETURN_ERROR",
        )

    def _require_int(
        self,
        node,
        actual_type,
        context,
        code="TYPE_ERROR",
    ):
        if actual_type != "int":
            self.error(
                node,
                f"{context} must have type int, "
                f"not {actual_type}.",
                code,
            )

    def _record_expression(self, node, result_type, lvalue=False):
        self.expression_types[id(node)] = result_type
        self.expression_lvalues[id(node)] = lvalue
        return result_type

    def _analyze_expression(self, node):
        if isinstance(node, IntegerLiteral):
            return self._record_expression(node, "int")

        if isinstance(node, Identifier):
            symbol = self.symbol_table.lookup(node.name)

            if symbol is None:
                self.error(
                    node,
                    f"Undeclared identifier '{node.name}'.",
                    "NAME_ERROR",
                )

            if symbol.kind == "function":
                self.error(
                    node,
                    f"Function '{node.name}' cannot be used "
                    "as a variable.",
                    "NAME_ERROR",
                )

            self.resolved_symbols[id(node)] = symbol
            return self._record_expression(
                node,
                "int",
                lvalue=True,
            )

        if isinstance(node, CallExpr):
            function = self.symbol_table.lookup_global(node.name)

            if function is None or function.kind != "function":
                self.error(
                    node,
                    f"Undefined function '{node.name}'.",
                    "CALL_ERROR",
                )

            if len(node.arguments) != len(function.parameters):
                self.error(
                    node,
                    f"Function '{node.name}' expects "
                    f"{len(function.parameters)} argument(s), "
                    f"but received {len(node.arguments)}.",
                    "CALL_ERROR",
                )

            for argument in node.arguments:
                argument_type = self._analyze_expression(argument)

                self._require_int(
                    argument,
                    argument_type,
                    "Function argument",
                    code="CALL_ERROR",
                )

            self.resolved_symbols[id(node)] = function

            return self._record_expression(
                node,
                function.type,
            )

        if isinstance(node, ParenthesizedExpr):
            result_type = self._analyze_expression(node.expression)

            return self._record_expression(
                node,
                result_type,
                self.expression_lvalues.get(
                    id(node.expression),
                    False,
                ),
            )

        if isinstance(node, UnaryExpr):
            operand_type = self._analyze_expression(node.operand)

            self._require_int(
                node.operand,
                operand_type,
                "Unary operand",
            )

            if node.operator not in ("+", "-", "!"):
                self.error(
                    node,
                    f"Unsupported unary operator '{node.operator}'.",
                    "UNSUPPORTED_FEATURE",
                )

            return self._record_expression(node, "int")

        if isinstance(node, BinaryExpr):
            left_type = self._analyze_expression(node.left)
            right_type = self._analyze_expression(node.right)

            self._require_int(
                node.left,
                left_type,
                "Left operand",
            )

            self._require_int(
                node.right,
                right_type,
                "Right operand",
            )

            supported_operators = {
                "+", "-", "*", "/", "%",
                "<", "<=", ">", ">=", "==", "!=",
                "&&", "||",
            }

            if node.operator not in supported_operators:
                self.error(
                    node,
                    f"Unsupported binary operator '{node.operator}'.",
                    "UNSUPPORTED_FEATURE",
                )

            return self._record_expression(node, "int")

        if isinstance(node, AssignmentExpr):
            target_type = self._analyze_expression(node.target)

            if not self.expression_lvalues.get(
                id(node.target),
                False,
            ):
                self.error(
                    node.target,
                    "Assignment target must be a modifiable variable.",
                    "TYPE_ERROR",
                )

            value_type = self._analyze_expression(node.value)

            self._require_int(
                node.target,
                target_type,
                "Assignment target",
            )

            self._require_int(
                node.value,
                value_type,
                "Assignment value",
            )

            return self._record_expression(node, "int")

        self.error(
            node,
            "Unsupported expression.",
            "UNSUPPORTED_FEATURE",
        )


def analyze(program, filename="<input>"):
    analyzer = SemanticAnalyzer(filename)
    return analyzer.analyze(program)
