

from lexer.lexer import tokenize
from parser.parser import parse
from parser.ast_nodes import dump_ast
from backend.backend_generator import generate_assembly


def compile_source(source, filename="<input>"):
    # Step 1: Lexical Analysis
    tokens = tokenize(source, filename)

    # Step 2: Syntax Analysis
    ast = parse(tokens, filename)

    return ast


def dump_ast_output(ast):
    return dump_ast(ast)


def compile_to_assembly(qbe_il, output_file):
    # Step 3: Generate Assembly using QBE Backend
    return generate_assembly(qbe_il, output_file)

def dump_ast_output(ast):
    return dump_ast(ast)
