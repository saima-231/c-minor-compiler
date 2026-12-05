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
| 50 positive/negative test cases | Test suite | Final diversified test run required |
| 100 malformed inputs | Test suite | Final diversified test run required |
| Maximum 5-second malformed-input timeout | test_srs.py | subprocess timeout |
| Reproducible setup instructions | README.md | Manual setup verification |
| User documentation | docs/USER_GUIDE.md | Documentation review |
| Developer documentation | docs/DEVELOPER_REPORT.md | Documentation review |

## Verification Status

The initial automated test runner reported 152 passed and 0 failed executions.

However, the positive and invalid test cases must be diversified before claiming that all distinct-case requirements are satisfied.

Requirements should be marked fully verified only after the corresponding implementation and tests have been reviewed.
