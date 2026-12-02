



import argparse

from lexer.lexer import tokenize
from driver.compiler import compile_source, dump_ast_output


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
        "--check",
        action="store_true",
        help="Check source syntax without generating output"
    )

    args = parser.parse_args()

    if args.capabilities:
        print("C Minor Compiler")
        print("Lexer: Available")
        print("Parser: Available")
        print("AST: Available")
        print("QBE Backend: Available (IL to Assembly tested)")
        print("Student IR integration: Pending")
        print("Target: amd64_sysv")
        return

    if not args.source:
        parser.print_help()
        return

    try:
        with open(args.source, "r", encoding="utf-8") as file:
            source_code = file.read()

        if args.dump_tokens:
            tokens = tokenize(source_code, args.source)

            for token in tokens:
                print(
                    f"{token.type:<15} "
                    f"{token.value:<15} "
                    f"Line: {token.line}, "
                    f"Column: {token.column}"
                )

            return

        ast = compile_source(source_code, args.source)

        if args.dump_ast:
            print(dump_ast_output(ast))

        elif args.check:
            print("Syntax check successful!")
            print("Source file:", args.source)

        else:
            print("Compilation successful!")
            print("Source file:", args.source)
            print("Note: Assembly generation is not integrated yet.")

    except Exception as error:
        print("Compilation failed:")
        print(error)


if __name__ == "__main__":
    main()
