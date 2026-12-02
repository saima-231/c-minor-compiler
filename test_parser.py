
from lexer.lexer import tokenize
from parser.parser import parse, ParserError
from parser.ast_nodes import dump_ast


def test_valid(name, source):
    try:
        ast = parse(tokenize(source), "test.cm")
        print(f"PASS: {name}")
        return ast
    except (ParserError, Exception) as error:
        print(f"FAIL: {name} - {error}")
        return None


def test_invalid(name, source):
    try:
        parse(tokenize(source), "test.cm")
        print(f"FAIL: {name} - Invalid input accepted")
    except ParserError:
        print(f"PASS: {name}")
    except Exception as error:
        print(f"FAIL: {name} - {error}")


# Positive tests

test_valid(
    "Basic main function",
    "int main(void) { return 0; }"
)

test_valid(
    "Local variables and arithmetic",
    "int main(void) { int a = 10; int b = 5; return a + b * 2; }"
)

test_valid(
    "Function prototype and definition",
    "int add(int, int); int main(void) { return add(2, 3); } "
    "int add(int a, int b) { return a + b; }"
)

test_valid(
    "If-else statement",
    "int main(void) { if (1) return 0; else return 1; }"
)

test_valid(
    "While loop",
    "int main(void) { int i = 0; while (i < 5) { i = i + 1; } return 0; }"
)

test_valid(
    "For loop",
    "int main(void) { for (int i = 0; i < 5; i = i + 1) { ; } return 0; }"
)

test_valid(
    "Recursive function",
    "int fact(int n) { if (n <= 1) return 1; "
    "return n * fact(n - 1); } "
    "int main(void) { return fact(5); }"
)

test_valid(
    "Operator precedence",
    "int main(void) { return 2 + 3 * 4 == 14 && !0; }"
)

test_valid(
    "Nested parentheses",
    "int main(void) { return ((2 + 3) * (4 - 1)); }"
)

test_valid(
    "Empty for-loop expressions",
    "int main(void) { for (;;) { break; } return 0; }"
)


# Negative tests

test_invalid(
    "Missing semicolon",
    "int main(void) { return 0 }"
)

test_invalid(
    "Missing closing parenthesis",
    "int main(void { return 0; }"
)

test_invalid(
    "Missing function body",
    "int main(void) return 0;"
)

test_invalid(
    "Invalid expression",
    "int main(void) { int x = ; return 0; }"
)

test_invalid(
    "Empty function parameter list",
    "int main() { return 0; }"
)


# AST output example

ast = parse(
    tokenize("int main(void) { int x = 5; return x + 2; }"),
    "example.cm"
)

print("\nAST OUTPUT:")
print(dump_ast(ast))


# Official SRS acceptance examples

test_valid(
    "SRS B.1 - Precedence, comments and local variables",
    """
    int main(void) {
        // A directive-looking #include is just a comment.
        int a = 10;
        int b = 2;
        int total = a + b * 3;
        if (total != 16) return 1;
        return 0;
    }
    """
)

test_valid(
    "SRS B.2 - Prototypes and recursion",
    """
    int fact(int n);
    int main(void) {
        if (fact(5) != 120) return 1;
        return 0;
    }
    int fact(int n) {
        if (n <= 1) return 1;
        return n * fact(n - 1);
    }
    """
)

test_valid(
    "SRS B.3 - Loops, continue, shadowing and short circuit",
    """
    int main(void) {
        int sum = 0;
        int touched = 0;
        for (int i = 1; i <= 5; i = i + 1) {
            if (i == 3) continue;
            { int sum = 9; sum = sum + 1; }
            sum = sum + i;
        }
        if (0 && (touched = 1)) return 1;
        if (1 || (touched = 2)) { ; }
        if (sum != 12) return 1;
        if (touched != 0) return 1;
        return 0;
    }
    """
)

# Additional SRS parser edge cases

def check_parser_case(name, source, should_pass=True):
    try:
        parse(tokenize(source), "edge_test.cm")
        if should_pass:
            print(f"PASS: {name}")
        else:
            print(f"FAIL: {name} - Expected parser error, but parsing succeeded")
    except ParserError as error:
        if should_pass:
            print(f"FAIL: {name} - {error}")
        else:
            print(f"PASS: {name}")
    except Exception as error:
        print(f"FAIL: {name} - Unexpected error: {error}")


# Valid cases
check_parser_case(
    "Void function and zero-argument call",
    """
    void display(void) { return; }
    int main(void) {
        display();
        return 0;
    }
    """
)

check_parser_case(
    "Six function parameters",
    """
    int add(int a, int b, int c, int d, int e, int f);
    int main(void) { return 0; }
    """
)

check_parser_case(
    "Unnamed prototype parameters",
    """
    int add(int, int);
    int main(void) { return 0; }
    """
)

check_parser_case(
    "For loop with omitted expressions",
    """
    int main(void) {
        int i = 0;
        for (; i < 5; ) {
            i = i + 1;
        }
        return i;
    }
    """
)

check_parser_case(
    "Chained assignment",
    """
    int main(void) {
        int a;
        int b;
        int c;
        a = b = c = 5;
        return a;
    }
    """
)

check_parser_case(
    "Null statement and declarations after statements",
    """
    int main(void) {
        ;
        int a = 5;
        a = a + 1;
        return a;
    }
    """
)


# Invalid cases
check_parser_case(
    "Seven function parameters rejected",
    """
    int test(int a, int b, int c, int d, int e, int f, int g);
    int main(void) { return 0; }
    """,
    should_pass=False
)

check_parser_case(
    "Unnamed parameter in function definition rejected",
    """
    int test(int, int b) { return b; }
    int main(void) { return 0; }
    """,
    should_pass=False
)

check_parser_case(
    "Global variable declaration rejected",
    """
    int x;
    int main(void) { return 0; }
    """,
    should_pass=False
)

# SRS nesting limit tests

# Function body counts as the first block level.
blocks_16 = "int main(void) {" + "{ " * 15 + "return 0;" + " }" * 15 + "}"
blocks_17 = "int main(void) {" + "{ " * 16 + "return 0;" + " }" * 16 + "}"

check_parser_case("16 nested block levels accepted", blocks_16)
check_parser_case(
    "17 nested block levels rejected",
    blocks_17,
    should_pass=False
)

expression_16 = "(" * 16 + "1" + ")" * 16
expression_17 = "(" * 17 + "1" + ")" * 17

check_parser_case(
    "16 expression nesting levels accepted",
    f"int main(void) {{ return {expression_16}; }}"
)

check_parser_case(
    "17 expression nesting levels rejected",
    f"int main(void) {{ return {expression_17}; }}",
    should_pass=False
)