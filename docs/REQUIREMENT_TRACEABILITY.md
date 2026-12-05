# C Minor Compiler — SRS Requirement Traceability

| Requirement | Implementation | Verification |
|---|---|---|
| Python implementation | Entire compiler | Source inspection |
| Lexical analysis | lexer/ | test_lexer.py, test_lexer_srs.py |
| Syntax analysis | parser/ | test_parser.py |
| Abstract Syntax Tree | parser/ast_nodes.py | Parser tests |
| Semantic analysis | semantic/ | test_srs.py |
| Symbol tables | semantic/symbol_table.py | Semantic tests |
| Student IR | ir/ | IR inspection and integration tests |
| QBE backend | backend/ | Backend integration tests |
| Compiler driver | driver/compiler.py, main.py | CLI tests |
| 32 KiB source limit | lexer/ | Lexer SRS tests |
| 2048-character line limit | lexer/ | Lexer SRS tests |
| 4000-token limit | lexer/ | Lexer SRS tests |
| 16-level block nesting | parser/ | Parser SRS tests |
| 16-level expression nesting | parser/ | Parser SRS tests |
| Maximum 6 function parameters | parser/ | Parser SRS tests |
| At least 32 user-defined functions | Compiler pipeline | test_srs.py |
| At least 64 local declarations | Compiler pipeline | test_srs.py |
| 50 positive/negative test cases | Test suite | test_srs.py: 25 positive, 25 negative, 100 malformed inputs |
| 100 malformed inputs | Test suite | test_srs.py: 25 positive, 25 negative, 100 malformed inputs |
| Maximum 5-second malformed-input timeout | test_srs.py | subprocess timeout |
| Reproducible setup instructions | README.md | Manual setup verification |
| User documentation | docs/USER_GUIDE.md | Documentation review |
| Developer documentation | docs/DEVELOPER_REPORT.md | Documentation review |

## Verification Status

The automated test runner reports 152 unique inputs passed and 0 failed, including 25 positive cases, 25 negative cases, 100 malformed-input variations, and capacity checks for 32 functions and 64 local declarations. Each malformed input has a timeout of 5 seconds.

All listed automated test checks passed in the latest run.
