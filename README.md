# C Minor Compiler

A Python-based compiler for the C Minor programming language. The compiler implements lexical analysis, syntax analysis, semantic analysis, intermediate representation generation, and native code generation using QBE 1.3.

## 1. Project Information

- **Language:** Python
- **Source language:** C Minor
- **Backend:** QBE 1.3
- **Target:** Linux x86-64
- **ABI:** System V AMD64
- **Object format:** ELF
- **Supported source extensions:** `.cm`, `.c`

## 2. Compiler Architecture

The compiler follows this pipeline:

```text
C Minor Source Code
        |
        v
   Lexical Analysis
        |
        v
   Syntax Analysis
        |
        v
      AST
        |
        v
 Semantic Analysis
        |
        v
   Student IR Generation
        |
        v
    QBE IL Conversion
        |
        v
   QBE 1.3 Backend
        |
        v
   Assembly Generation
        |
        v
 Object File / Executable
```
## 3. Requirements

- Ubuntu or Linux
- Python 3
- QBE 1.3
- Git

## 4. Setup

Clone the repository:

    git clone git@github.com:saima-231/c-minor-compiler.git
    cd c-minor-compiler

Install the compiler:

    python3 -m pip install -e .

## 5. Usage

Check a source file:

    python3 main.py program.cm --check

Generate assembly:

    python3 main.py program.cm

Build an executable:

    python3 main.py program.cm --build

Show help:

    python3 main.py --help

Show compiler information:

    python3 main.py --version
    python3 main.py --capabilities

## 6. Running Tests

    python3 test_lexer.py
    python3 test_lexer_srs.py
    python3 test_parser.py
    python3 test_srs.py

## 7. Project Structure

- lexer/: Lexical analysis and tokens
- parser/: Syntax analysis and AST
- semantic/: Semantic analysis and symbol tables
- ir/: Student intermediate representation
- backend/: QBE conversion and native code generation
- driver/: Compiler pipeline
- main.py: Compiler command-line interface

## 8. Backend

The compiler uses QBE 1.3 as its native backend.
Target platform: Linux x86-64.
ABI: System V AMD64.
LLVM is not currently supported.

## 9. Team Contributions

- Saima: Lexer, parser, and AST
- Fariba: Semantic analysis and Student IR
- Chaity: Backend and compiler driver

## 10. Notes

- The compiler is implemented in Python.
- QBE must be installed separately.
- C preprocessing is disabled.
- Only the QBE backend is supported.
