
from lexer.lexer import tokenize
from parser.parser import parse
from parser.ast_nodes import dump_ast


def compile_source(source, filename="<input>"):
    # Step 1: Lexical Analysis
    tokens = tokenize(source, filename)

    # Step 2: Syntax Analysis
    ast = parse(tokens, filename)

    return ast


def dump_ast_output(ast):
    return dump_ast(ast)
