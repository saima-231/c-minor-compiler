
import argparse
import sys
from pathlib import Path

from lexer.lexer import tokenize
from driver.compiler import (
    compile_source,
    compile_to_ir,
    compile_source_to_qbe,
    compile_to_assembly,
    compile_to_object,
    compile_to_executable,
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

    parser.add_argument(
        "--build",
        action="store_true",
        help="Generate assembly, object file and executable"
    )

    parser.add_argument(
        "--backend",
        choices=["qbe"],
        default="qbe",
        help="Select native backend (only QBE is supported)"
    )

    args = parser.parse_args()
    if not args.source and not args.capabilities:
        parser.error("the following arguments are required: source")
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
        print("Object Generation: Available")
        print("Executable Generation: Available")
        print("Accepted Source Files: .cm, .c")
        print("Preprocessor: Disabled")
        print("LLVM Backend: Not Supported")
        print("Backend Selection: Single backend (QBE)")
        print("Maximum Source Size: 32768 bytes")
        print("Maximum Source Line Length: 2048 characters")
        print("Maximum Tokens: 4000")
        print("Maximum Block Nesting: 16")
        print("Maximum Expression Nesting: 16")
        print("Maximum Function Parameters: 6")
        return 0

    if not args.source:
        parser.print_help()
        return 0

    # Validate incompatible options
    stage_dumps = (
        args.dump_tokens
        or args.dump_ast
        or args.dump_symbols
        or args.dump_ir
        or args.emit_backend_ir
    )

    if args.check and (stage_dumps or args.build):
        parser.error(
            "--check cannot be combined with dump or build options."
        )

    if args.build and stage_dumps:
        parser.error(
            "--build cannot be combined with dump options."
        )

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
            if not (args.dump_ast or args.dump_symbols or args.dump_ir or args.emit_backend_ir):
                return 0

        # AST dump
        if args.dump_ast:
            ast = compile_source(
                source_code,
                args.source
            )
            print(dump_ast_output(ast))
            if not (args.dump_symbols or args.dump_ir or args.emit_backend_ir):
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

                print("Backend IR file:", backend_ir_path)
            else:
                print(qbe_il)

            if not (args.dump_symbols or args.dump_ir):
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

        # Semantic Analysis and Student IR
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
            return 0

        # Build requires Linux x86-64 toolchain
        if args.build and sys.platform != "linux":
            raise RuntimeError(
                "Executable building requires Linux x86-64. "
                "Please use Ubuntu or WSL."
            )

        # Generate QBE IL
        _, _, _, qbe_il = compile_source_to_qbe(
            source_code,
            args.source
        )

        # Generate Assembly
        assembly_file = args.output or str(
            source_path.with_suffix(".s")
        )

        assembly_path = compile_to_assembly(
            qbe_il,
            assembly_file
        )

        print("Assembly file:", assembly_path)

        # Generate Object and Executable
        if args.build:
            assembly_path = Path(assembly_path)

            object_path = assembly_path.with_suffix(".o")
            executable_path = assembly_path.with_suffix("")

            compile_to_object(
                assembly_path,
                object_path
            )

            compile_to_executable(
                object_path,
                executable_path
            )

            print("Object file:", object_path)
            print("Executable:", executable_path)

        print("Compilation successful!")
        print("Source file:", args.source)

        return 0

    except Exception as error:
        print("Compilation failed:", file=sys.stderr)
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
