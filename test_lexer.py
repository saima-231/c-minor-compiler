
from lexer.lexer import tokenize, LexerError


# Test 1: All supported operators
source1 = """
int main(void) {
    int a = 10;
    int b = 5;

    a + b;
    a - b;
    a * b;
    a / b;
    a % b;

    a == b;
    a != b;
    a < b;
    a <= b;
    a > b;
    a >= b;

    !a;
    a && b;
    a || b;

    return 0;
}
"""

print("TEST 1: Operators")
for token in tokenize(source1):
    print(token.type, token.value)


# Test 2: Comments
source2 = """
// Single-line comment
int main(void) {
    /* Multi-line
       comment */
    return 0;
}
"""

print("\nTEST 2: Comments")
for token in tokenize(source2):
    print(token.type, token.value)


# Test 3: CRLF line endings
source3 = "int main(void) {\r\nreturn 0;\r\n}"

print("\nTEST 3: CRLF")
for token in tokenize(source3):
    print(token.type, token.value, token.line, token.column)


# Test 4: Invalid character
source4 = "int main(void) { return @; }"

print("\nTEST 4: Invalid character")
try:
    tokenize(source4)
    print("ERROR: Invalid character was accepted")
except LexerError as error:
    print("Correctly rejected:", error)
