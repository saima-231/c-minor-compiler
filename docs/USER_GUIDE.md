# C Minor Compiler — User Guide

## 1. Introduction

The C Minor Compiler translates C Minor source programs into native x86-64 assembly using Python and QBE 1.3.

## 2. Requirements

- Ubuntu/Linux
- Python 3
- QBE 1.3
- GNU assembler and linker

## 3. Installation

Clone the repository:

    git clone git@github.com:saima-231/c-minor-compiler.git
    cd c-minor-compiler

Install the compiler:

    python3 -m pip install -e .

Verify installation:

    cminorcc --version
    cminorcc --help

Ensure QBE 1.3 is installed and available in PATH.

## 4. Source Files

The compiler accepts `.cm` and `.c` source files.

Example:

    int main(void) {
        int result = 10 + 20;
        return 0;
    }

Save the program as `example.cm`.

## 5. Compiler Commands

Check source code without generating assembly:

    cminorcc example.cm --check

Generate assembly:

    cminorcc example.cm

Build an executable:

    cminorcc example.cm --build

Display tokens:

    cminorcc example.cm --dump-tokens

Display AST:

    cminorcc example.cm --dump-ast

Display symbols:

    cminorcc example.cm --dump-symbols

Display Student IR:

    cminorcc example.cm --dump-ir

Generate backend IL:

    cminorcc example.cm --emit-backend-ir

Display compiler capabilities:

    cminorcc --capabilities

## 6. Running the Executable

After building:

    ./example

The program's exit status is the return value of its main function.

Check the exit status:

    echo $?

## 7. Error Handling

The compiler reports errors with a category, source file, line, column, and explanation when available.

Examples of error categories include:

- LEXICAL_ERROR
- SYNTAX_ERROR
- NAME_ERROR
- TYPE_ERROR
- CALL_ERROR
- RETURN_ERROR
- CONTROL_FLOW_ERROR
- UNSUPPORTED_FEATURE
- BACKEND_ERROR

## 8. Supported Language Features

- Integer variables and parameters
- Arithmetic and comparison expressions
- Logical operators
- Function declarations and definitions
- Function calls and recursion
- Blocks and nested scopes
- if/else statements
- while and for loops
- break and continue
- return statements

Unsupported features and preprocessing directives are rejected.

## 9. Running Tests

Run the test suite:

    python3 test_lexer.py
    python3 test_lexer_srs.py
    python3 test_parser.py
    python3 test_srs.py

## 10. Backend

The compiler currently supports QBE 1.3 and targets Linux x86-64 using the System V AMD64 ABI.

## 11. Output Files

The default compilation command:

    cminorcc example.cm

generates:

    example.s

The backend IL can be saved using:

    cminorcc example.cm --emit-backend-ir -o example.ssa

Building an executable:

    cminorcc example.cm --build

generates:

- example.s — native assembly
- example.o — object file
- example — executable program

GCC and the system assembler/linker are used for native object-file
generation and executable linking. GCC is not used to compile C Minor
source files.

## 12. Additional CLI Commands

Display compiler version:

    cminorcc --version

Display command-line help:

    cminorcc --help

## 13. Resource Limits

The compiler enforces these limits:

| Resource | Maximum |
|---|---:|
| Source file size | 32 KiB |
| Source line length | 2048 characters |
| Tokens | 4000 |
| Block nesting | 16 |
| Expression nesting | 16 |
| Function parameters | 6 |

Programs exceeding supported limits are rejected with diagnostics.

## 14. Language Restrictions

- C preprocessing is disabled.
- Preprocessor directives are rejected.
- Global variables are not supported.
- Only the documented C Minor language features are accepted.
- The compiler targets Linux x86-64 using the System V AMD64 ABI.
