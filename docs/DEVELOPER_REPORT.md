# C Minor Compiler — Developer Report

## 1. Project Overview

This project implements a compiler for the C Minor programming language using Python. It translates source programs into native assembly through the QBE 1.3 backend.

## 2. System Architecture

The compiler consists of the following stages:

1. **Lexical Analysis:** Converts source characters into tokens and reports lexical errors.
2. **Syntax Analysis:** Checks grammatical structure and constructs an Abstract Syntax Tree.
3. **Semantic Analysis:** Checks declarations, scopes, names, function calls, types, and control flow.
4. **Student IR Generation:** Converts the AST into the project's intermediate representation.
5. **QBE IL Conversion:** Converts Student IR into QBE Intermediate Language.
6. **Backend Generation:** Invokes QBE to generate native assembly.

## 3. Implementation Technologies

- Python 3
- QBE 1.3
- Ubuntu/Linux
- Git and GitHub
- System V AMD64 ABI
- ELF object format

The implementation uses Python standard-library modules and does not require third-party Python runtime packages.

## 4. Project Modules

| Module | Responsibility |
|---|---|
| lexer | Tokenization and lexical diagnostics |
| parser | Grammar analysis and AST construction |
| semantic | Semantic validation and symbol tables |
| ir | Student intermediate representation |
| backend | QBE IL conversion and assembly generation |
| driver | Coordination of compiler stages |
| main.py | Command-line interface |

## 5. Design Decisions

- Python is used for compiler implementation as required by the project specification.
- QBE 1.3 is used as the native backend.
- The target platform is Linux x86-64.
- The System V AMD64 ABI is used.
- C preprocessing is disabled.
- LLVM is not implemented; QBE is the supported backend.

## 6. Resource Limits

The compiler enforces the following documented limits:

- Maximum source size: 32 KiB
- Maximum source line length: 2048 characters
- Maximum tokens: 4000
- Maximum block nesting: 16
- Maximum expression nesting: 16
- Maximum function parameters: 6

## 7. Testing

Existing test files:

- test_lexer.py
- test_lexer_srs.py
- test_parser.py
- test_srs.py

The SRS test runner reported 152 unique inputs passed and 0 failed in the latest run. Coverage includes 25 positive cases, 25 negative cases, 100 malformed-input variations across 10 error categories, and capacity checks for 32 function definitions and 64 local declarations. Each malformed-input execution has a 5-second timeout.

## 8. Team Contributions

- Saima: Lexer, parser, and AST.
- Fariba: Semantic analysis and Student IR.
- Chaity: Backend and compiler driver.

## 9. Current Limitations

- Only the QBE backend is supported.
- C preprocessing is disabled.
- Unsupported language features are rejected.
- The compiler targets Linux x86-64.

## 10. Conclusion

The project implements the major stages of a C Minor compiler, from source analysis through native code generation. The automated lexer, parser, and SRS test suites passed in the latest verification run.

## 11. Build and Verification Commands

Run the compiler test suite:

    python3 test_lexer.py
    python3 test_lexer_srs.py
    python3 test_parser.py
    python3 test_srs.py

Check a source program:

    python3 main.py example.cm --check

Generate Student IR:

    python3 main.py example.cm --dump-ir

Generate backend IL:

    python3 main.py example.cm --emit-backend-ir

Generate assembly, object file, and executable:

    python3 main.py example.cm --build

Run the generated executable:

    ./example

The project requires Python 3 and QBE 1.3. GCC and the system
assembler/linker are used for native object and executable generation.

## 12. Third-Party Tools and AI Assistance

### Third-Party Tools

- QBE 1.3 is used as the external backend for native assembly generation.
- GCC and the system assembler/linker are used for object-file generation
  and executable linking.
- Python standard-library modules are used by the compiler implementation.
- QBE 1.3 is used as the external backend compiler.
- Upstream project and source: http://c9x.me/compile/
- The QBE license is included in third_party/QBE-LICENSE.
- QBE is an external dependency and is not included in this repository.

### AI Assistance Disclosure

AI assistance (ChatGPT) was used during project development for technical
guidance, debugging support, test-case preparation, and documentation
improvement.

The project team reviewed the implementation, executed the tests, and
verified the compiler's behavior. The team remains responsible for the
submitted implementation and its correctness.
