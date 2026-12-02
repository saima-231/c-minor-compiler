
from parser.ast_nodes import (
    Program,
    Parameter,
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


class ParserError(Exception):
    def __init__(
        self,
        message,
        line,
        column,
        filename="<input>",
        code="SYNTAX_ERROR",
        severity="ERROR",
    ):
        self.message = message
        self.line = line
        self.column = column
        self.filename = filename
        self.code = code
        self.severity = severity

        super().__init__(message)

    def __str__(self):
        return (
            f"{self.severity} [{self.code}] "
            f"{self.filename}:{self.line}:{self.column}: "
            f"{self.message}"
        )


class Parser:

    MAX_NESTING = 16
    MAX_PARAMETERS = 6

    def __init__(self, tokens, filename="<input>"):
        self.tokens = list(tokens)
        self.position = 0
        self.filename = filename
        self.block_depth = 0
        self.expression_depth = 0

    # ---------- Token handling ----------

    def current(self):
        if self.position >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.position]

    def peek(self, offset=1):
        index = self.position + offset

        if index >= len(self.tokens):
            return self.tokens[-1]

        return self.tokens[index]

    def advance(self):
        token = self.current()

        if token.type != "EOF":
            self.position += 1

        return token

    def match(self, *types):
        if self.current().type in types:
            return self.advance()
        return None

    def expect(self, token_type, description=None):
        token = self.current()

        if token.type != token_type:
            expected = description or token_type
            actual = token.value or token.type

            raise ParserError(
                f"Expected {expected}, found '{actual}'",
                token.line,
                token.column,
                self.filename,
            )

        return self.advance()

    def make_node(self, node_class, start, end, **kwargs):
        if end is None:
            end = start

        end_length = max(len(end.value), 1)

        return node_class(
            line=start.line,
            column=start.column,
            end_line=end.line,
            end_column=end.column + end_length,
            **kwargs,
        )

    def error(self, message):
        token = self.current()

        raise ParserError(
            message,
            token.line,
            token.column,
            self.filename,
        )

    def enter_expression(self, token):
        self.expression_depth += 1

        if self.expression_depth > self.MAX_NESTING:
            self.expression_depth -= 1

            raise ParserError(
                "Expression nesting exceeds 16 levels",
                token.line,
                token.column,
                self.filename,
            )

    def leave_expression(self):
        self.expression_depth -= 1

    # ---------- Program and functions ----------

    def parse(self):
        start = self.current()
        externals = []

        while self.current().type != "EOF":
            externals.append(self.parse_external())

        end = self.expect("EOF")

        return self.make_node(
            Program,
            start,
            end,
            externals=externals,
        )

    def parse_external(self):
        start = self.current()

        if start.type not in ("INT", "VOID"):
            self.error("Expected a function declaration or definition")

        return_type = self.advance().value

        name_token = self.expect("IDENTIFIER", "function name")
        self.expect("LPAREN")

        params = []

        if self.match("VOID"):
            # void must be the only parameter-list item.
            pass

        elif self.current().type == "INT":
            params = self.parse_parameters(
                allow_unnamed=True
            )

        else:
            self.error(
                "Expected 'void' or an int parameter; "
                "empty parameter lists are not supported"
            )

        self.expect("RPAREN")

        if self.match("SEMICOLON"):
            return self.make_node(
                FunctionDecl,
                start,
                self.tokens[self.position - 1],
                return_type=return_type,
                name=name_token.value,
                params=params,
            )

        for parameter in params:
            if parameter.name is None:
                raise ParserError(
                    "Function definitions require parameter names",
                    parameter.line,
                    parameter.column,
                    self.filename,
                )

        body = self.parse_block()

        return self.make_node(
            FunctionDef,
            start,
            self.tokens[self.position - 1],
            return_type=return_type,
            name=name_token.value,
            params=params,
            body=body,
        )

    def parse_parameters(self, allow_unnamed):
        params = []

        while True:
            start = self.expect("INT")

            name = None

            if self.current().type == "IDENTIFIER":
                name = self.advance().value
            elif not allow_unnamed:
                self.error("Expected parameter name")

            end = self.tokens[self.position - 1]

            params.append(
                self.make_node(
                    Parameter,
                    start,
                    end,
                    name=name,
                )
            )

            if len(params) > self.MAX_PARAMETERS:
                raise ParserError(
                    "A function may have at most 6 parameters",
                    start.line,
                    start.column,
                    self.filename,
                )

            if not self.match("COMMA"):
                break

            if self.current().type != "INT":
                self.error("Expected an int parameter after ','")

        return params

    # ---------- Declarations and blocks ----------

    def parse_local_decl(self):
        start = self.expect("INT")
        name = self.expect("IDENTIFIER", "variable name")

        initializer = None

        if self.match("ASSIGN"):
            initializer = self.parse_assignment()

        end = self.expect("SEMICOLON")

        return self.make_node(
            VarDecl,
            start,
            end,
            name=name.value,
            initializer=initializer,
        )

    def parse_block(self):
        start = self.expect("LBRACE")

        self.block_depth += 1

        if self.block_depth > self.MAX_NESTING:
            self.block_depth -= 1

            raise ParserError(
                "Block nesting exceeds 16 levels",
                start.line,
                start.column,
                self.filename,
            )

        try:
            items = []

            while self.current().type not in (
                "RBRACE",
                "EOF",
            ):
                if self.current().type == "INT":
                    items.append(self.parse_local_decl())
                else:
                    items.append(self.parse_statement())

            end = self.expect("RBRACE")

            return self.make_node(
                Block,
                start,
                end,
                items=items,
            )

        finally:
            self.block_depth -= 1

    # ---------- Statements ----------

    def parse_statement(self):
        token_type = self.current().type

        if token_type == "LBRACE":
            return self.parse_block()

        if token_type == "IF":
            return self.parse_if()

        if token_type == "WHILE":
            return self.parse_while()

        if token_type == "FOR":
            return self.parse_for()

        if token_type == "BREAK":
            start = self.advance()
            end = self.expect("SEMICOLON")

            return self.make_node(
                BreakStmt, start, end
            )

        if token_type == "CONTINUE":
            start = self.advance()
            end = self.expect("SEMICOLON")

            return self.make_node(
                ContinueStmt, start, end
            )

        if token_type == "RETURN":
            return self.parse_return()

        if token_type == "INT":
            self.error(
                "A local declaration must appear inside a block "
                "or as a for-loop initializer"
            )

        return self.parse_expression_statement()

    def parse_if(self):
        start = self.expect("IF")
        self.expect("LPAREN")

        condition = self.parse_assignment()

        self.expect("RPAREN")

        then_branch = self.parse_statement()
        else_branch = None

        if self.match("ELSE"):
            else_branch = self.parse_statement()

        return self.make_node(
            IfStmt,
            start,
            self.tokens[self.position - 1],
            condition=condition,
            then_branch=then_branch,
            else_branch=else_branch,
        )

    def parse_while(self):
        start = self.expect("WHILE")
        self.expect("LPAREN")

        condition = self.parse_assignment()

        self.expect("RPAREN")

        body = self.parse_statement()

        return self.make_node(
            WhileStmt,
            start,
            self.tokens[self.position - 1],
            condition=condition,
            body=body,
        )

    def parse_for(self):
        start = self.expect("FOR")
        self.expect("LPAREN")

        initializer = None

        if self.current().type == "INT":
            initializer = self.parse_local_decl()
        else:
            if self.current().type != "SEMICOLON":
                initializer = self.parse_assignment()

            self.expect("SEMICOLON")

        condition = None

        if self.current().type != "SEMICOLON":
            condition = self.parse_assignment()

        self.expect("SEMICOLON")

        update = None

        if self.current().type != "RPAREN":
            update = self.parse_assignment()

        self.expect("RPAREN")

        body = self.parse_statement()

        return self.make_node(
            ForStmt,
            start,
            self.tokens[self.position - 1],
            initializer=initializer,
            condition=condition,
            update=update,
            body=body,
        )

    def parse_return(self):
        start = self.expect("RETURN")
        expression = None

        if self.current().type != "SEMICOLON":
            expression = self.parse_assignment()

        end = self.expect("SEMICOLON")

        return self.make_node(
            ReturnStmt,
            start,
            end,
            expression=expression,
        )

    def parse_expression_statement(self):
        start = self.current()
        expression = None

        if self.current().type != "SEMICOLON":
            expression = self.parse_assignment()

        end = self.expect("SEMICOLON")

        return self.make_node(
            ExprStmt,
            start,
            end,
            expression=expression,
        )

    # ---------- Expressions ----------

    # Assignment is right-associative.
    def parse_assignment(self):
        start = self.current()
        left = self.parse_logical_or()

        if self.match("ASSIGN"):
            right = self.parse_assignment()

            return self.make_node(
                AssignmentExpr,
                start,
                self.tokens[self.position - 1],
                target=left,
                value=right,
            )

        return left

    # Logical OR: lowest binary precedence.
    def parse_logical_or(self):
        start = self.current()
        left = self.parse_logical_and()

        while self.match("OR"):
            operator = self.tokens[self.position - 1]
            right = self.parse_logical_and()

            left = self.make_node(
                BinaryExpr,
                start,
                self.tokens[self.position - 1],
                left=left,
                operator=operator.value,
                right=right,
            )

        return left

    def parse_logical_and(self):
        start = self.current()
        left = self.parse_equality()

        while self.match("AND"):
            operator = self.tokens[self.position - 1]
            right = self.parse_equality()

            left = self.make_node(
                BinaryExpr,
                start,
                self.tokens[self.position - 1],
                left=left,
                operator=operator.value,
                right=right,
            )

        return left

    def parse_equality(self):
        start = self.current()
        left = self.parse_relational()

        while self.current().type in (
            "EQUAL",
            "NOT_EQUAL",
        ):
            operator = self.advance()
            right = self.parse_relational()

            left = self.make_node(
                BinaryExpr,
                start,
                self.tokens[self.position - 1],
                left=left,
                operator=operator.value,
                right=right,
            )

        return left

    def parse_relational(self):
        start = self.current()
        left = self.parse_additive()

        while self.current().type in (
            "LESS",
            "LESS_EQUAL",
            "GREATER",
            "GREATER_EQUAL",
        ):
            operator = self.advance()
            right = self.parse_additive()

            left = self.make_node(
                BinaryExpr,
                start,
                self.tokens[self.position - 1],
                left=left,
                operator=operator.value,
                right=right,
            )

        return left

    def parse_additive(self):
        start = self.current()
        left = self.parse_multiplicative()

        while self.current().type in (
            "PLUS",
            "MINUS",
        ):
            operator = self.advance()
            right = self.parse_multiplicative()

            left = self.make_node(
                BinaryExpr,
                start,
                self.tokens[self.position - 1],
                left=left,
                operator=operator.value,
                right=right,
            )

        return left

    def parse_multiplicative(self):
        start = self.current()
        left = self.parse_unary()

        while self.current().type in (
            "MULTIPLY",
            "DIVIDE",
            "MODULO",
        ):
            operator = self.advance()
            right = self.parse_unary()

            left = self.make_node(
                BinaryExpr,
                start,
                self.tokens[self.position - 1],
                left=left,
                operator=operator.value,
                right=right,
            )

        return left

    def parse_unary(self):
        if self.current().type in (
            "PLUS",
            "MINUS",
            "NOT",
        ):
            start = self.advance()

            self.enter_expression(start)

            try:
                operand = self.parse_unary()

                return self.make_node(
                    UnaryExpr,
                    start,
                    self.tokens[self.position - 1],
                    operator=start.value,
                    operand=operand,
                )

            finally:
                self.leave_expression()

        return self.parse_primary()

    def parse_primary(self):
        token = self.current()

        if token.type == "INTEGER":
            self.advance()

            return self.make_node(
                IntegerLiteral,
                token,
                token,
                value=int(token.value),
            )

        if token.type == "IDENTIFIER":
            self.advance()

            if not self.match("LPAREN"):
                return self.make_node(
                    Identifier,
                    token,
                    token,
                    name=token.value,
                )

            self.enter_expression(token)

            try:
                arguments = []

                if self.current().type != "RPAREN":
                    arguments.append(
                        self.parse_assignment()
                    )

                    while self.match("COMMA"):
                        arguments.append(
                            self.parse_assignment()
                        )

                end = self.expect("RPAREN")

                return self.make_node(
                    CallExpr,
                    token,
                    end,
                    name=token.value,
                    arguments=arguments,
                )

            finally:
                self.leave_expression()

        if token.type == "LPAREN":
            start = self.advance()

            self.enter_expression(start)

            try:
                expression = self.parse_assignment()
                end = self.expect("RPAREN")

                return self.make_node(
                    ParenthesizedExpr,
                    start,
                    end,
                    expression=expression,
                )

            finally:
                self.leave_expression()

        self.error(
            "Expected an integer, identifier, function call, "
            "or parenthesized expression"
        )


def parse(tokens, filename="<input>"):
    return Parser(tokens, filename).parse()
