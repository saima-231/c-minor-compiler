
from lexer.lexer import tokenize, LexerError


def test_valid(name, source):
    try:
        tokenize(source)
        print(f"PASS: {name}")
    except LexerError as error:
        print(f"FAIL: {name} - {error}")


def test_invalid(name, source, expected_code):
    try:
        tokenize(source)
        print(f"FAIL: {name} - Input was accepted")
    except LexerError as error:
        if error.code == expected_code:
            print(f"PASS: {name}")
        else:
            print(f"FAIL: {name} - Got {error.code}")


# Valid cases
test_valid(
    "Maximum signed integer",
    "int main(void) { return 2147483647; }"
)

test_valid(
    "Zero integer",
    "int main(void) { return 0; }"
)

test_valid(
    "Comments containing directive text",
    "// #include <stdio.h>\nint main(void) { return 0; }"
)

test_valid(
    "ASCII identifier",
    "int main(void) { int value_1 = 10; return value_1; }"
)

test_valid(
    "CRLF line endings",
    "int main(void) {\r\nreturn 0;\r\n}"
)


# Invalid cases
test_invalid(
    "Integer overflow",
    "int main(void) { return 2147483648; }",
    "UNSUPPORTED_FEATURE"
)

test_invalid(
    "Leading zero",
    "int main(void) { return 012; }",
    "UNSUPPORTED_FEATURE"
)

test_invalid(
    "Hexadecimal integer",
    "int main(void) { return 0x10; }",
    "UNSUPPORTED_FEATURE"
)

test_invalid(
    "Preprocessor directive",
    "#include <stdio.h>\nint main(void) { return 0; }",
    "UNSUPPORTED_PREPROCESSING_DIRECTIVE"
)

test_invalid(
    "Alternative preprocessing directive",
    "%:define X 5\nint main(void) { return 0; }",
    "UNSUPPORTED_PREPROCESSING_DIRECTIVE"
)

test_invalid(
    "Line splicing",
    "int main(void) {\\\nreturn 0; }",
    "UNSUPPORTED_LINE_SPLICING"
)

test_invalid(
    "Non-ASCII identifier",
    "int main(void) { int café = 1; return 0; }",
    "LEXICAL_ERROR"
)
