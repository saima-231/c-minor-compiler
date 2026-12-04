

import argparse
import sys
from pathlib import Path

from lexer.lexer import tokenize
from driver.compiler import (
    compile_source,
    compile_to_ir,
    compile_source_to_qbe,
    compile_to_assembly,
    dump_ast_output,
    dump_ir_output,
)


def print_tokens(tokens):
    for token in tokens:
        print(
            f"{token.type:<15} "
            f"{token.value:<15} "
            f"Line: {token.line}, "
            f"Column: {token.column}"
        )


def main():
    parser = argparse.ArgumentParser(
        description="C Minor Compiler"
    )

    parser.add_argument(
        "source",
        nargs="?",
        help="Input C Minor source file"
    )

    parser.add_argument(
        "-o",
        "--output",
        help="Output file"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="C Minor Compiler 1.0"
    )

    parser.add_argument(
        "--capabilities",
        action="store_true",
        help="Show compiler capabilities"
    )

    parser.add_argument(
        "--dump-ast",
        action="store_true",
        help="Display Abstract Syntax Tree"
    )

    parser.add_argument(
        "--dump-tokens",
        action="store_true",
        help="Display tokens"
    )

    parser.add_argument(
        "--dump-symbols",
        action="store_true",
        help="Display symbol table"
    )

    parser.add_argument(
        "--dump-ir",
        action="store_true",
        help="Display Student IR"
    )

    parser.add_argument(
        "--emit-backend-ir",
        action="store_true",
        help="Generate and display QBE backend IL"
    )

    parser.add_argument(
        "--check",
        action="store_true",
        help="Check source without generating assembly"
    )

    args = parser.parse_args()

    # Compiler capabilities
    if args.capabilities:
        print("C Minor Compiler")
        print("Language: C Minor")
        print("Compiler Version: 1.0")
        print("Target: Linux x86-64")
        print("ABI: System V AMD64")
        print("Object Format: ELF")
        print("Backend: QBE")
        print("Backend Version: QBE 1.3")
        print("Backend Target: amd64_sysv")
        print("Lexer: Available")
        print("Parser: Available")
        print("AST: Available")
        print("Semantic Analysis: Available")
        print("Symbol Tables: Available")
        print("Student IR: Available")
        print("QBE IL Conversion: Available")
        print("Assembly Generation: Available")
        print("Accepted Source Files: .cm, .c")
        print("Preprocessor: Disabled")
        print("LLVM Backend: Not Supported")
        print("Backend Selection: Single backend (QBE)")
        return 0

    if not args.source:
        parser.print_help()
        return 0

    try:
        source_path = Path(args.source)

        source_code = source_path.read_text(
            encoding="utf-8"
        )

        # Token dump
        if args.dump_tokens:
            tokens = tokenize(
                source_code,
                args.source
            )
            print_tokens(tokens)
            return 0

        # AST dump
        if args.dump_ast:
            ast = compile_source(
                source_code,
                args.source
            )
            print(dump_ast_output(ast))
            return 0

        # Backend IL generation
        if args.emit_backend_ir:
            _, _, _, qbe_il = compile_source_to_qbe(
                source_code,
                args.source
            )

            if args.output:
                backend_ir_path = Path(args.output)

                backend_ir_path.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                backend_ir_path.write_text(
                    qbe_il,
                    encoding="utf-8"
                )

                print(
                    "Backend IR file:",
                    backend_ir_path
                )
            else:
                print(qbe_il)

            return 0

        # Source checking
        if args.check:
            compile_to_ir(
                source_code,
                args.source
            )

            print("Compilation check successful!")
            print("Source file:", args.source)
            return 0

        # Semantic analysis and Student IR
        _, semantic_result, ir_program = compile_to_ir(
            source_code,
            args.source
        )

        if args.dump_symbols:
            print("SYMBOL TABLE")
            print(semantic_result.symbol_table.dump())

        if args.dump_ir:
            print("STUDENT IR")
            print(dump_ir_output(ir_program))

        if args.dump_symbols or args.dump_ir:
            if not args.output:
                return 0

        # QBE IL generation
        _, _, _, qbe_il = compile_source_to_qbe(
            source_code,
            args.source
        )

        # Assembly generation
        output_file = args.output or str(
            source_path.with_suffix(".s")
        )

        assembly_path = compile_to_assembly(
            qbe_il,
            output_file
        )

        print("Compilation successful!")
        print("Source file:", args.source)
        print("Assembly file:", assembly_path)

        return 0

    except Exception as error:
        print("Compilation failed:", file=sys.stderr)
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
