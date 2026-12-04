
from parser.ast_nodes import (
    FunctionDef,
    FunctionDecl,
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

from ir.ir_nodes import (
    IRProgram,
    IRFunction,
    IRConstant,
    IRVariable,
    IRTemporary,
    IRLabel,
    IRMove,
    IRUnary,
    IRBinary,
    IRCompare,
    IRCall,
    IRJump,
    IRBranch,
    IRReturn,
)


class IRGenerationError(Exception):
    """Raised when Student IR generation fails."""
    pass


class IRGenerator:
    def __init__(self, semantic_result):
        self.semantic_result = semantic_result

        self.program = None
        self.current_function = None

        self.temp_count = 0
        self.label_count = 0

        # Each entry contains break and continue targets.
        self.loop_stack = []

    # ==========================================
    # TEMPORARIES AND LABELS
    # ==========================================

    def new_temp(self):
        name = f"t{self.temp_count}"
        self.temp_count += 1
        return IRTemporary(name)

    def new_label(self, prefix="L"):
        name = f"{prefix}{self.label_count}"
        self.label_count += 1
        return name

    def emit(self, instruction):
        self.current_function.instructions.append(instruction)

    # ==========================================
    # SEMANTIC SYMBOL HELPERS
    # ==========================================

    def get_symbol(self, node):
        symbol = self.semantic_result.get_symbol(node)

        if symbol is None:
            raise IRGenerationError(
                f"No resolved symbol for {type(node).__name__} "
                f"at {node.line}:{node.column}."
            )

        return symbol

    def make_variable(self, symbol):
        if symbol.kind not in ("variable", "parameter"):
            raise IRGenerationError(
                f"'{symbol.name}' is not a variable or parameter."
            )

        return IRVariable(
            name=symbol.name,
            symbol_id=symbol.symbol_id,
        )

    def get_lvalue(self, node):
        # Parentheses do not change the identity of an lvalue.
        if isinstance(node, ParenthesizedExpr):
            return self.get_lvalue(node.expression)

        if isinstance(node, Identifier):
            symbol = self.get_symbol(node)
            return self.make_variable(symbol)

        raise IRGenerationError(
            "Unsupported assignment target."
        )

    # ==========================================
    # PROGRAM AND FUNCTION GENERATION
    # ==========================================

    def generate(self, program):
        self.program = IRProgram()

        for external in program.externals:
            # Prototypes do not generate function bodies.
            if isinstance(external, FunctionDecl):
                continue

            if isinstance(external, FunctionDef):
                self.generate_function(external)
                continue

            raise IRGenerationError(
                f"Unsupported external declaration: "
                f"{type(external).__name__}"
            )

        return self.program

    def generate_function(self, node):
        self.temp_count = 0
        self.label_count = 0
        self.loop_stack = []

        parameters = []

        for parameter in node.params:
            symbol = self.get_symbol(parameter)
            parameters.append(self.make_variable(symbol))

        function = IRFunction(
            name=node.name,
            return_type=node.return_type,
            parameters=parameters,
        )

        self.current_function = function

        self.generate_statement(node.body)

        self.program.functions.append(function)
        self.current_function = None

    # ==========================================
    # STATEMENT GENERATION
    # ==========================================

    def generate_statement(self, node):

        # Block
        if isinstance(node, Block):
            for item in node.items:
                self.generate_statement(item)
            return

        # Variable declaration
        if isinstance(node, VarDecl):
            if node.initializer is not None:
                value = self.generate_expression(node.initializer)

                symbol = self.get_symbol(node)
                destination = self.make_variable(symbol)

                self.emit(IRMove(destination, value))

            return

        # Expression statement
        if isinstance(node, ExprStmt):
            if node.expression is not None:
                self.generate_expression(node.expression)
            return

        # If / else
        if isinstance(node, IfStmt):
            true_label = self.new_label("if_true")
            false_label = self.new_label("if_false")
            end_label = self.new_label("if_end")

            condition = self.generate_expression(node.condition)

            if node.else_branch is not None:
                self.emit(
                    IRBranch(
                        condition,
                        true_label,
                        false_label,
                    )
                )

                self.emit(IRLabel(true_label))
                self.generate_statement(node.then_branch)
                self.emit(IRJump(end_label))

                self.emit(IRLabel(false_label))
                self.generate_statement(node.else_branch)

                self.emit(IRLabel(end_label))

            else:
                self.emit(
                    IRBranch(
                        condition,
                        true_label,
                        end_label,
                    )
                )

                self.emit(IRLabel(true_label))
                self.generate_statement(node.then_branch)

                self.emit(IRLabel(end_label))

            return

        # While loop
        if isinstance(node, WhileStmt):
            condition_label = self.new_label("while_cond")
            body_label = self.new_label("while_body")
            end_label = self.new_label("while_end")

            self.emit(IRLabel(condition_label))

            condition = self.generate_expression(node.condition)

            self.emit(
                IRBranch(
                    condition,
                    body_label,
                    end_label,
                )
            )

            self.emit(IRLabel(body_label))

            self.loop_stack.append({
                "break": end_label,
                "continue": condition_label,
            })

            try:
                self.generate_statement(node.body)
            finally:
                self.loop_stack.pop()

            self.emit(IRJump(condition_label))
            self.emit(IRLabel(end_label))

            return

        # For loop
        if isinstance(node, ForStmt):

            # Initialization
            if node.initializer is not None:
                if isinstance(node.initializer, VarDecl):
                    self.generate_statement(node.initializer)
                else:
                    self.generate_expression(node.initializer)

            condition_label = self.new_label("for_cond")
            body_label = self.new_label("for_body")
            update_label = self.new_label("for_update")
            end_label = self.new_label("for_end")

            self.emit(IRLabel(condition_label))

            if node.condition is None:
                self.emit(IRJump(body_label))
            else:
                condition = self.generate_expression(node.condition)

                self.emit(
                    IRBranch(
                        condition,
                        body_label,
                        end_label,
                    )
                )

            self.emit(IRLabel(body_label))

            self.loop_stack.append({
                "break": end_label,
                "continue": update_label,
            })

            try:
                self.generate_statement(node.body)
            finally:
                self.loop_stack.pop()

            self.emit(IRLabel(update_label))

            if node.update is not None:
                self.generate_expression(node.update)

            self.emit(IRJump(condition_label))
            self.emit(IRLabel(end_label))

            return

        # Break
        if isinstance(node, BreakStmt):
            if not self.loop_stack:
                raise IRGenerationError(
                    "'break' encountered outside a loop."
                )

            self.emit(
                IRJump(self.loop_stack[-1]["break"])
            )
            return

        # Continue
        if isinstance(node, ContinueStmt):
            if not self.loop_stack:
                raise IRGenerationError(
                    "'continue' encountered outside a loop."
                )

            self.emit(
                IRJump(self.loop_stack[-1]["continue"])
            )
            return

        # Return
        if isinstance(node, ReturnStmt):
            value = None

            if node.expression is not None:
                value = self.generate_expression(node.expression)

            self.emit(IRReturn(value))
            return

        raise IRGenerationError(
            f"Unsupported statement: {type(node).__name__}"
        )

    # ==========================================
    # EXPRESSION GENERATION
    # ==========================================

    def generate_expression(self, node):

        # Integer literal
        if isinstance(node, IntegerLiteral):
            return IRConstant(node.value)

        # Variable reference
        if isinstance(node, Identifier):
            symbol = self.get_symbol(node)
            return self.make_variable(symbol)

        # Parenthesized expression
        if isinstance(node, ParenthesizedExpr):
            return self.generate_expression(node.expression)

        # Unary expression
        if isinstance(node, UnaryExpr):
            operand = self.generate_expression(node.operand)

            if node.operator == "+":
                return operand

            if node.operator == "-":
                destination = self.new_temp()

                self.emit(
                    IRUnary(
                        destination,
                        "-",
                        operand,
                    )
                )

                return destination

            if node.operator == "!":
                destination = self.new_temp()

                self.emit(
                    IRCompare(
                        destination,
                        operand,
                        "==",
                        IRConstant(0),
                    )
                )

                return destination

            raise IRGenerationError(
                f"Unsupported unary operator: {node.operator}"
            )

        # Assignment
        if isinstance(node, AssignmentExpr):
            # SRS: evaluate RHS before storing the target.
            value = self.generate_expression(node.value)

            destination = self.get_lvalue(node.target)

            self.emit(
                IRMove(
                    destination,
                    value,
                )
            )

            # Assignment expression evaluates to its assigned value.
            return value

        # Function call
        if isinstance(node, CallExpr):
            arguments = []

            # Python evaluates this loop from left to right.
            for argument in node.arguments:
                arguments.append(
                    self.generate_expression(argument)
                )

            result_type = self.semantic_result.get_type(node)

            destination = None

            if result_type == "int":
                destination = self.new_temp()

            self.emit(
                IRCall(
                    destination=destination,
                    function_name=node.name,
                    arguments=arguments,
                )
            )

            return destination

        # Binary expression
        if isinstance(node, BinaryExpr):

            # Short-circuit operators need control-flow instructions.
            if node.operator in ("&&", "||"):
                return self.generate_short_circuit(node)

            left = self.generate_expression(node.left)
            right = self.generate_expression(node.right)

            destination = self.new_temp()

            comparison_operators = {
                "<", "<=", ">", ">=", "==", "!="
            }

            if node.operator in comparison_operators:
                self.emit(
                    IRCompare(
                        destination,
                        left,
                        node.operator,
                        right,
                    )
                )

            else:
                self.emit(
                    IRBinary(
                        destination,
                        left,
                        node.operator,
                        right,
                    )
                )

            return destination

        raise IRGenerationError(
            f"Unsupported expression: {type(node).__name__}"
        )

    # ==========================================
    # SHORT-CIRCUIT BOOLEAN GENERATION
    # ==========================================

    def generate_short_circuit(self, node):
        destination = self.new_temp()

        rhs_label = self.new_label("logic_rhs")
        true_label = self.new_label("logic_true")
        false_label = self.new_label("logic_false")
        end_label = self.new_label("logic_end")

        left = self.generate_expression(node.left)

        if node.operator == "&&":
            # False left operand skips the right operand.
            self.emit(
                IRBranch(
                    left,
                    rhs_label,
                    false_label,
                )
            )

        else:
            # True left operand skips the right operand.
            self.emit(
                IRBranch(
                    left,
                    true_label,
                    rhs_label,
                )
            )

        self.emit(IRLabel(rhs_label))

        right = self.generate_expression(node.right)

        self.emit(
            IRBranch(
                right,
                true_label,
                false_label,
            )
        )

        self.emit(IRLabel(true_label))
        self.emit(
            IRMove(
                destination,
                IRConstant(1),
            )
        )
        self.emit(IRJump(end_label))

        self.emit(IRLabel(false_label))
        self.emit(
            IRMove(
                destination,
                IRConstant(0),
            )
        )

        self.emit(IRLabel(end_label))

        return destination


# ==========================================
# PUBLIC INTERFACE
# ==========================================

def generate_ir(program, semantic_result):
    generator = IRGenerator(semantic_result)
    return generator.generate(program)
