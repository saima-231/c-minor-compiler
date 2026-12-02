
from lexer.tokens import (
    Token,
    KEYWORDS,
    TWO_CHAR_TOKENS,
    SINGLE_CHAR_TOKENS,
)


class LexerError(Exception):
    def __init__(
        self, code, message, line, column,
        filename="<input>", severity="ERROR"
    ):
        self.code = code
        self.message = message
        self.line = line
        self.column = column
        self.filename = filename
        self.severity = severity

        super().__init__(message)

    def __str__(self):
        return (
            f"{self.severity} [{self.code}] "
            f"{self.filename}:{self.line}:{self.column}: "
            f"{self.message}"
        )


class Lexer:

    def __init__(self, source):
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1

    def current_char(self):
        if self.position >= len(self.source):
            return None
        return self.source[self.position]

    def peek(self):
        next_position = self.position + 1

        if next_position >= len(self.source):
            return None

        return self.source[next_position]

    def advance(self):
        char = self.current_char()

        if char is None:
            return None

        self.position += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    @staticmethod
    def is_ascii_letter(char):
        return char is not None and (
            "a" <= char <= "z" or "A" <= char <= "Z"
        )

    @staticmethod
    def is_ascii_digit(char):
        return char is not None and "0" <= char <= "9"

    def skip_whitespace(self):
        while self.current_char() is not None:
            if self.current_char() in " \t\r\n":
                self.advance()
            else:
                break

    def is_line_prefix(self):
        line_start = self.source.rfind("\n", 0, self.position) + 1
        previous_text = self.source[line_start:self.position]
        return all(char in " \t\r" for char in previous_text)

    def check_preprocessor_directive(self):
        char = self.current_char()

        is_hash_directive = (
            char == "#" and self.is_line_prefix()
        )

        is_alternative_directive = (
            char == "%"
            and self.peek() == ":"
            and self.is_line_prefix()
        )

        if is_hash_directive or is_alternative_directive:
            raise LexerError(
                "UNSUPPORTED_PREPROCESSING_DIRECTIVE",
                "Preprocessing directives are not supported",
                self.line,
                self.column,
            )

    def validate_source_limits(self):
        # Maximum source size: 32 KiB
        if len(self.source.encode("utf-8")) > 32768:
            raise LexerError(
                "RESOURCE_LIMIT_ERROR",
                "Source file exceeds 32 KiB",
                1,
                1,
            )

        # Maximum line length: 2048 characters
        for line_number, line_text in enumerate(
            self.source.split("\n"), start=1
        ):
            line_text = line_text.rstrip("\r")

            if len(line_text) > 2048:
                raise LexerError(
                    "RESOURCE_LIMIT_ERROR",
                    "Source line exceeds 2048 characters",
                    line_number,
                    2049,
                )

    def validate_no_line_splicing(self):
        line = 1
        column = 1
        i = 0

        while i < len(self.source):
            char = self.source[i]

            if char == "\\" and i + 1 < len(self.source):
                if self.source[i + 1] == "\n" or (
                    self.source[i + 1] == "\r"
                    and i + 2 < len(self.source)
                    and self.source[i + 2] == "\n"
                ):
                    raise LexerError(
                        "UNSUPPORTED_LINE_SPLICING",
                        "Backslash-newline splicing is not supported",
                        line,
                        column,
                    )

            if char == "\n":
                line += 1
                column = 1
            else:
                column += 1

            i += 1

    def skip_comment(self):
        # Single-line comment: //
        if self.current_char() == "/" and self.peek() == "/":
            while self.current_char() is not None:
                if self.advance() == "\n":
                    break
            return True

        # Multi-line comment: /* ... */
        if self.current_char() == "/" and self.peek() == "*":
            start_line = self.line
            start_column = self.column

            self.advance()
            self.advance()

            while self.current_char() is not None:
                if self.current_char() == "*" and self.peek() == "/":
                    self.advance()
                    self.advance()
                    return True

                self.advance()

            raise LexerError(
                "LEXICAL_ERROR",
                "Unterminated block comment",
                start_line,
                start_column,
            )

        return False

    def read_number(self):
        start_line = self.line
        start_column = self.column
        value = ""

        while self.is_ascii_digit(self.current_char()):
            value += self.advance()

        # Reject hexadecimal, octal-style and other suffixed forms.
        next_char = self.current_char()

        if (
            self.is_ascii_letter(next_char)
            or next_char == "_"
            or next_char == "."
        ):
            raise LexerError(
                "UNSUPPORTED_FEATURE",
                "Only decimal integer literals are supported",
                start_line,
                start_column,
            )

        # Leading zeros other than the literal zero are not allowed.
        if len(value) > 1 and value.startswith("0"):
            raise LexerError(
                "UNSUPPORTED_FEATURE",
                "Leading-zero integer literals are not supported",
                start_line,
                start_column,
            )

        number = int(value)

        if number > 2147483647:
            raise LexerError(
                "UNSUPPORTED_FEATURE",
                "Integer literal exceeds the signed 32-bit range",
                start_line,
                start_column,
            )

        return Token("INTEGER", value, start_line, start_column)

    def read_identifier(self):
        start_line = self.line
        start_column = self.column
        value = ""

        while True:
            char = self.current_char()

            if (
                self.is_ascii_letter(char)
                or self.is_ascii_digit(char)
                or char == "_"
            ):
                value += self.advance()
            else:
                break

        token_type = KEYWORDS.get(value, "IDENTIFIER")

        return Token(token_type, value, start_line, start_column)

    def tokenize(self):
        self.validate_source_limits()
        self.validate_no_line_splicing()

        tokens = []

        while self.current_char() is not None:
            self.skip_whitespace()

            if self.current_char() is None:
                break

            self.check_preprocessor_directive()

            if self.skip_comment():
                continue

            char = self.current_char()

            # ASCII identifiers and keywords
            if self.is_ascii_letter(char) or char == "_":
                tokens.append(self.read_identifier())
                continue

            # Decimal integer literals
            if self.is_ascii_digit(char):
                tokens.append(self.read_number())
                continue

            start_line = self.line
            start_column = self.column

            # Two-character operators
            two_chars = char + (self.peek() or "")

            if two_chars in TWO_CHAR_TOKENS:
                self.advance()
                self.advance()

                tokens.append(
                    Token(
                        TWO_CHAR_TOKENS[two_chars],
                        two_chars,
                        start_line,
                        start_column,
                    )
                )
                continue

            # Single-character operators and punctuation
            if char in SINGLE_CHAR_TOKENS:
                self.advance()

                tokens.append(
                    Token(
                        SINGLE_CHAR_TOKENS[char],
                        char,
                        start_line,
                        start_column,
                    )
                )
                continue

            raise LexerError(
                "LEXICAL_ERROR",
                f"Unexpected character '{char}'",
                self.line,
                self.column,
            )

        if len(tokens) > 4000:
            token = tokens[4000]

            raise LexerError(
                "RESOURCE_LIMIT_ERROR",
                "Source file exceeds 4000 tokens",
                token.line,
                token.column,
            )

        tokens.append(
            Token("EOF", "", self.line, self.column)
        )

        return tokens


def tokenize(source, filename="<input>"):
    try:
        return Lexer(source).tokenize()
    except LexerError as error:
        error.filename = filename
        raise
