# C Minor Compiler — SRS v1.0 Requirement Traceability

**Reference:** C Minor Compiler Software Requirements Specification, Version 1.0, 9 October 2026.

## 1. Verification conventions

- **PASS — automated:** The relevant automated test passed.
- **PASS — manual:** The behavior was exercised manually and passed.
- **INSPECTED:** Source or configuration was inspected, but a dedicated test was not demonstrated.
- **PARTIAL:** Some evidence exists, but the complete requirement has not been demonstrated.
- **NOT VERIFIED:** No sufficient evidence is currently recorded.

A passing general test suite does not automatically prove every individual SRS requirement.

## 2. Requirement traceability

| SRS requirement | Implementation / verification check | Expected result | Observed result and evidence | Status |
|---|---|---|---|---|
| CM-SCP-001 | Full compiler pipeline; positive and negative tests | Accept compulsory programs and reject invalid programs | 25 positive and 25 negative cases passed; broader acceptance not fully mapped | PARTIAL |
| CM-SCP-002 | lexer/, parser/, semantic/, ir/, backend/ | Student-owned compiler stages and separate Student IR | Architecture and source inspected | INSPECTED |
| CM-SCP-003 | Lexer directive and line-splicing checks | One self-contained source file; reject preprocessing | Directive and line-splicing tests passed | PASS — automated |
| CM-SCP-004 | CLI assembly generation and build workflow | Generate .s, .o and executable | Assembly and executable workflows exercised in prior runtime checks | PASS — manual |
| CM-SCP-005 | Language profile and documentation | Describe C Minor as the defined course language | README and user guide inspected | INSPECTED |
| CM-SCP-006 | Stage dumps and runtime examples | Demonstrate complete source-to-executable trace with loop and call | Stage commands and runtime examples exercised; consolidated evidence package not yet recorded | PARTIAL |
| CM-SCP-007 | README, pyproject.toml, dependencies | Reproducible setup using approved dependencies | Setup instructions and dependency configuration inspected | INSPECTED |
| EXT-001 | Python source and pyproject.toml | Use an approved implementation language | Python implementation inspected | PASS — inspection |
| EXT-002 | lexer/ and parser/ | Student-authored scanning and parsing | Source implementation and tests inspected | PASS — inspection |
| EXT-003 | semantic/, ir/, backend/qbe_converter.py | Student-owned semantics, IR and lowering | Source architecture inspected; ownership walkthrough remains necessary | PARTIAL |
| EXT-004 | Backend configuration | Use exactly one approved backend family | QBE selected; QBE 1.3 executable responds to help command | PASS — manual |
| EXT-005 | Student IR and QBE conversion | Backend handles machine-level work, not source semantics | Conversion architecture inspected | INSPECTED |
| EXT-006 | backend/backend_generator.py | GCC receives generated assembly/object, not C Minor source | GCC commands use generated .s and .o paths | PASS — inspection |
| EXT-007 | Lexer and compiler pipeline | Never preprocess source | Directive and line-splicing rejection tests passed | PASS — automated |
| EXT-008 | README, developer report and test commands | Document reproducible commands, versions and results | Commands documented; exact versions and complete evidence still need recording | PARTIAL |
| EXT-009 | Developer report | Disclose tools, reused material and AI assistance | AI assistance and tools disclosed; exact license/source details need completion | PARTIAL |
| EXT-010 | Semantic and backend implementation | No project runtime; calls limited to same-file functions | Function implementation and runtime tests exercised | PASS — manual |
| CM-LANG-001 | Lexer, parser and semantic analyzer | Signed 32-bit int and permitted void usage | Relevant language implementation inspected; complete type-boundary suite not separately mapped | PARTIAL |
| CM-LANG-002 | Parser and semantic analyzer | Exactly one valid int main(void); no global objects | Global declaration rejection tested; all signature combinations not separately mapped | PARTIAL |
| CM-LANG-003 | Parser and semantic analyzer | 0–6 parameters, prototypes and recursion | Six parameters and recursion tested; seven parameters rejected | PASS — automated |
| CM-LANG-004 | Semantic analyzer | Scalar locals, scope rules and shadowing | Shadowing and declaration cases tested | PASS — automated |
| CM-LANG-005 | CLI and generated executable | Program result determined by main exit status | Runtime tests checked exit status | PASS — manual |
| CM-LANG-006 | --capabilities | Report language profile and exclusions | Capabilities output inspected previously; exact completeness needs final review | PARTIAL |
| CM-LEX-001 | lexer/lexer.py | ASCII identifiers, keywords and source positions | ASCII identifier and diagnostic-location tests passed; full reserved-word coverage not separately recorded | PARTIAL |
| CM-LEX-002 | Lexer SRS tests | Accept valid decimal literals and reject unsupported forms | Zero and maximum integer passed; overflow, leading zero and hexadecimal rejected | PASS — automated |
| CM-LEX-003 | Lexer SRS tests | Whitespace, comments and token boundaries | Comment, CRLF and comment-token behavior tested | PASS — automated |
| CM-LEX-004 | Lexer tests | Recognize required operators and reject unsupported operators | Required operator tests passed; unsupported-operator coverage needs explicit mapping | PARTIAL |
| CM-LEX-005 | Lexer SRS tests | Reject directives only at directive positions | #include and %:define rejected; directive text inside comments accepted | PASS — automated |
| CM-LEX-006 | Lexer SRS tests | Reject line splicing and handle CRLF/non-ASCII | Line-splicing, CRLF and non-ASCII tests passed | PASS — automated |
| CM-LEX-007 | Lexer tests | Controlled errors for invalid characters and literals | Invalid character and malformed literal tests passed | PASS — automated |
| CM-SYN-001 | parser/ and Appendix B tests | Implement compulsory grammar and precedence | Precedence, loops, functions and acceptance examples tested; full grammar mapping remains | PARTIAL |
| CM-SYN-002 | parser/ast_nodes.py | Construct inspectable AST | AST output inspected; parser tests passed | PASS — automated |
| CM-SYN-003 | AST source spans and --dump-ast | Preserve source spans and stable readable output | AST spans and output inspected | PASS — inspection |
| CM-SYN-004 | Parser tests | Enforce declaration placement and nearest unmatched if | Declaration restrictions and null statements tested; dangling-else case needs explicit evidence | PARTIAL |
| CM-SYN-005 | Parser malformed-input tests | Reject invalid syntax without crash or successful output | 100 malformed inputs passed; recovery quality and independent-error reporting need separate review | PARTIAL |
| CM-SEM-001 | semantic/analyzer.py and symbol_table.py | Resolve file, parameter, block and for scopes | Scope and shadowing cases tested; complete resolution mapping not recorded | PARTIAL |
| CM-SEM-002 | Semantic tests | Enforce declaration, uniqueness and function compatibility | Relevant negative and positive cases tested; full matrix not recorded | PARTIAL |
| CM-SEM-003 | Semantic analyzer | Track expression types and modifiable lvalues | Source inspected; complete lvalue/type matrix not separately tested | INSPECTED |
| CM-SEM-004 | Semantic analyzer | Validate calls, loop control, returns and main | Related acceptance and rejection tests passed; complete matrix not recorded | PARTIAL |
| CM-SEM-005 | Compiler pipeline | Prevent assembly generation after source errors | Pipeline ordering inspected; explicit preservation test for every source-error category not recorded | INSPECTED |
| CM-SEM-006 | --dump-symbols | Deterministic symbol information and resolution | Command exists; complete output and reproducibility evidence needed | PARTIAL |
| CM-SEM-007 | Runtime test policy | Avoid undefined behavior in compulsory runtime tests | Runtime audit cases used defined inputs; complete test inventory needs review | PARTIAL |
| CM-EXP-001 | Parser and IR tests | Support required expressions and operators | Arithmetic, precedence and expression tests passed | PASS — automated |
| CM-EXP-002 | Parser tests | Correct precedence, associativity and assignment lvalues | Precedence and chained assignment tested; full associativity matrix not recorded | PARTIAL |
| CM-EXP-003 | IR and backend runtime tests | Comparisons and logical expressions yield 0 or 1 | Runtime behavior partly exercised; full normalization tests needed | PARTIAL |
| CM-EXP-004 | Runtime arithmetic audit | Signed division truncates toward zero and remainder follows the specified identity | -7 / 3 and -7 % 3 checked at runtime | PASS — manual |
| CM-EXP-005 | Runtime short-circuit audit | && and || skip unnecessary right operands | Division-by-zero expressions on skipped branches tested; executable exited successfully | PASS — manual |
| CM-EXP-006 | IR generation and runtime tests | Preserve left-to-right evaluation and RHS-before-store assignment | Source inspected; side-effect sequencing matrix not recorded | INSPECTED |
| CM-EXP-007 | IR and backend runtime tests | Preserve sequencing through calls and expressions | Function and short-circuit runtime tests passed; complete sequencing coverage not recorded | PARTIAL |
| CM-EXP-008 | IR and backend implementation | Preserve signed 32-bit results for defined inputs | QBE word lowering inspected; complete boundary runtime suite not recorded | PARTIAL |
| CM-STM-001 | Parser and SRS tests | Support compulsory statements | If, while, for, break, continue, return and null-statement cases tested | PASS — automated |
| CM-STM-002 | Parser tests | Support omitted for expressions and for-initializer scope | Omitted for expressions tested; complete scope cases need explicit evidence | PARTIAL |
| CM-STM-003 | Parser, semantic and runtime tests | Correct break and continue behavior | Loop acceptance example tested; full nested-loop runtime matrix not recorded | PARTIAL |
| CM-STM-004 | Parser and runtime tests | Support int/void functions, prototypes and recursion | Void function, prototypes, zero-argument calls and recursion tested | PASS — automated/manual |
| CM-STM-005 | Semantic tests | Enforce return type and expression rules | Relevant implementation inspected; complete return mismatch matrix not recorded | PARTIAL |
| CM-STM-006 | Semantic tests | Require final top-level return in every int function | Source and acceptance behavior inspected; dedicated complete test evidence needed | INSPECTED |
| CM-IR-001 | ir/ | Provide a separate inspectable Student IR | Student IR dump inspected and distinct from QBE IL | PASS — inspection |
| CM-IR-002 | ir/ir_nodes.py and ir/ir_generator.py | Represent required values, operations, branches, calls and returns | IR output inspected; complete operation coverage not recorded | PARTIAL |
| CM-IR-003 | IR and runtime tests | Preserve control flow, loops, recursion and short-circuiting | Loop, recursion and short-circuit runtime examples exercised | PASS — manual |
| CM-IR-004 | --dump-ir | Provide deterministic Student IR distinct from backend IL | Student IR dump inspected; repeat-run comparison not recorded | PARTIAL |
| CM-CG-001 | backend/qbe_converter.py | Translate Student IR to valid QBE IL | Backend IL generated and accepted by QBE in integration runs | PASS — manual |
| CM-CG-002 | QBE converter | Lower variables, temporaries, branches, calls and returns | Source and generated backend IL inspected | INSPECTED |
| CM-CG-003 | QBE converter and runtime tests | Preserve signed word operations and control-flow semantics | Runtime arithmetic and short-circuit cases passed | PARTIAL |
| CM-CG-004 | Backend generation and build | Generate .s, .o and executable using external tools | Assembly and executable generation exercised | PASS — manual |
| CM-CG-005 | --capabilities and CLI | Identify selected backend and expose only supported choices | QBE selection inspected; complete option matrix needs review | PARTIAL |
| CM-CG-006 | backend/backend_generator.py | Invoke QBE with amd64_sysv target | QBE command and target inspected; QBE 1.3 executable responds | PASS — inspection/manual |
| CM-CG-007 | Backend failure test | Propagate backend failure, preserve old .s and clean temporary output | Invalid QBE IL returned exit status 1; existing assembly remained unchanged; temporary directory context used | PASS — manual |
| CM-CG-008 | Executable generation | Export main and link using normal Linux facilities | Runtime executable tests passed | PASS — manual |
| CM-CG-009 | Student IR-to-QBE implementation | Student-owned lowering logic | Converter source inspected | INSPECTED |
| CM-CLI-001 | pyproject.toml and main.py | Provide runnable cminorcc and default .s output | Entry point configured; installed command should be verified in clean environment | PARTIAL |
| CM-CLI-002 | main.py | Implement required CLI options | Options inspected and exercised in previous workflow | PARTIAL |
| CM-CLI-003 | main.py | Deterministic dumps, backend IL output and option conflict handling | CLI branches inspected; full stdout/file and conflict matrix not recorded | PARTIAL |
| CM-CLI-004 | --capabilities | Report language, target, backend, version and limits | Output inspected previously; exact completeness needs final review | PARTIAL |
| CM-CLI-005 | main.py | Return 0, 1 and 2 for required outcomes; separate stdout/stderr | Success and compilation error paths inspected; full exit-code matrix not recorded | PARTIAL |
| CM-DIA-001 | Lexer, parser, semantic and backend errors | Provide structured source and external-tool diagnostics | Source diagnostic format inspected; backend failure now reports tool, command and exit status | PASS — inspection/manual |
| CM-DIA-002 | Diagnostic classes | Distinguish all required diagnostic categories or equivalents | Lexer/parser/semantic codes inspected; complete category coverage not verified | PARTIAL |
| CM-DIA-003 | Lexer SRS tests | Reject directives and recognizable unsupported features | Directive, line-splicing and unsupported literal cases passed | PASS — automated |
| CM-DIA-004 | Malformed-input tests and CLI | Handle malformed input and failures without hangs or crashes | 100 malformed-input cases passed with five-second per-case timeout | PASS — automated |
| CM-NFR-001 | README and Linux workflow | Build and run offline after dependencies are installed | Linux/WSL workflow exercised; offline clean-install demonstration not recorded | PARTIAL |
| CM-NFR-002 | Capacity and lexer/parser tests | Meet all documented minimum limits | Source, line, token, nesting, parameter, function and local limits tested in relevant suites | PARTIAL |
| CM-NFR-003 | test_srs.py | Handle at least 100 malformed inputs within five seconds each | 100 malformed-input variations passed; test runner uses five-second timeout | PASS — automated |
| CM-NFR-004 | Dump and output tests | Reproduce stage outputs for identical inputs and configuration | Determinism inspected but repeat-run comparison not recorded | INSPECTED |
| CM-NFR-005 | backend/backend_generator.py | Use safe structured process arguments | subprocess.run receives argument lists, not shell command strings | PASS — inspection |
| CM-VER-001 | This traceability ledger | Record every compulsory ID with expected, observed and evidence | Individual records created; several remain partial or unverified | PARTIAL |
| CM-VER-002 | test_srs.py and individual suites | Cover at least 50 positive/negative cases and compulsory language behavior | 25 positive and 25 negative cases passed; full requirement coverage not established by count alone | PARTIAL |
| CM-VER-003 | End-to-end runtime examples | Execute source through compiler, backend, assembler and linker; verify exit status and no C compilation | Runtime arithmetic, short-circuit and function-call examples exercised; consolidated proof still needed | PARTIAL |
| CM-VER-004 | README and developer report | Record reproducible commands, versions and exit statuses | Commands documented; exact tool-version and exit-status evidence incomplete | PARTIAL |
| CM-VER-005 | Runtime and negative tests | Avoid undefined behavior and verify meaningful failures | Runtime audits used defined cases; complete negative diagnostic/location inventory not recorded | PARTIAL |
| CM-VER-006 | Final acceptance evidence | Clean build, all requirements, artifacts, docs and walkthrough | Tests and several runtime checks pass; final complete acceptance package not yet assembled | PARTIAL |
| CM-DEL-001 | README and repository | Submit source, runnable command, dependencies, tests and reproducibility instructions | Main files and setup/test instructions present; dependency download/version details need review | PARTIAL |
| CM-DEL-002 | docs/USER_GUIDE.md | Document grammar, exclusions, flags, exits, target and limits | User guide includes output, CLI and limits; accepted grammar and exit-code table need completion | PARTIAL |
| CM-DEL-003 | docs/DEVELOPER_REPORT.md | Explain all compulsory implementation stages and decisions | Team, tools and verification sections present; detailed design/code pointers need review | PARTIAL |
| CM-DEL-004 | Evidence directory / walkthrough | Provide tokens, AST, symbols, IR, backend IL, assembly, object and executable evidence | Several outputs were generated during development; organized evidence set not yet verified | PARTIAL |
| CM-DEL-005 | Test results and this ledger | Submit results, traceability, licenses and assistance disclosure | Test totals and AI disclosure recorded; exact license/source details remain to be added | PARTIAL |
| CM-DEL-006 | Repository review | Provide self-contained student source, tests, docs and reproduction steps | Repository structure inspected; final clean-clone review remains | PARTIAL |
| CM-CHG-001 | SRS v1.0 | Follow formal amendment process for compulsory changes | No course-wide amendment evidence reviewed | INSPECTED |
| CM-CHG-002 | --capabilities and documentation | Identify optional features without replacing baseline | QBE-only baseline and restrictions documented; optional-feature audit needed | PARTIAL |
| CM-CHG-003 | Regression tests | Add automated regression for every corrected compulsory defect | Existing tests cover many cases; backend diagnostic correction currently has a manual regression check, not a committed automated test | PARTIAL |

## 3. Latest automated test results

Latest recorded command:

    python3 test_lexer.py
    python3 test_lexer_srs.py
    python3 test_parser.py
    python3 test_srs.py

Observed results:

- Lexer tests: passed.
- Lexer SRS tests: passed.
- Parser tests: passed.
- SRS runner: 152 unique inputs, 152 passed, 0 failed.
- SRS runner categories: 25 positive, 25 negative, 100 malformed-input variations.
- Capacity checks: 32 functions and 64 local declarations.
- Malformed-input timeout: 5 seconds per case.

These results establish the reported test-runner outcomes. They do not independently prove every compulsory requirement.

## 4. Manual backend and runtime checks

The following checks were exercised during development:

- QBE 1.3 executable responds to its help command.
- QBE target used: `amd64_sysv`.
- Signed division: `-7 / 3` produced `-2`.
- Signed remainder: `-7 % 3` produced `-1`.
- Logical AND and OR short-circuit checks avoided evaluating division-by-zero expressions on skipped branches.
- Function-call and recursive factorial runtime checks completed with exit status 0.
- Invalid QBE IL produced a nonzero exit status and reported the executable, command and exit status.
- Existing assembly output was preserved after the failed QBE generation attempt.

These were development checks. Add their exact source files, commands and captured outputs to the submission evidence package.

## 5. Remaining verification work

Before claiming full SRS acceptance:

1. Add an automated backend regression test for failure diagnostics, existing-output preservation and temporary-file cleanup.
2. Verify every diagnostic category and CLI exit code.
3. Verify `--emit-backend-ir` output behavior and the required `.ssa` format.
4. Capture repeat-run evidence for deterministic dumps and generated intermediate outputs.
5. Complete the `--capabilities` and user-guide requirement review.
6. Record exact Python, QBE and GCC versions and QBE license/source information.
7. Assemble the complete source-to-executable evidence, including symbols, loop, function call, assembly, object and executable.
8. Perform a clean-clone installation and build test.
9. Complete the team ownership walkthrough.

## 6. Current conclusion

The latest automated test run passed all 152 reported unique inputs. Manual runtime and backend checks also passed as described above.

**This ledger does not declare full SRS compliance.** Requirements marked PARTIAL, INSPECTED or NOT VERIFIED must receive the missing tests, evidence or review before final acceptance is claimed.
