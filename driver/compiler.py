

from lexer.lexer import tokenize
from parser.parser import parse
from parser.ast_nodes import dump_ast
from semantic import analyze
from ir import generate_ir, dump_ir
from backend.qbe_converter import generate_qbe_il
from backend.backend_generator import (
    generate_assembly,
    generate_object,
    generate_executable,
)


def compile_source(source, filename="<input>"):
    # Step 1: Lexical Analysis
    tokens = tokenize(source, filename)

    # Step 2: Syntax Analysis
    ast = parse(tokens, filename)

    return ast


def compile_to_ir(source, filename="<input>"):
    # Step 1: Lexical Analysis
    tokens = tokenize(source, filename)

    # Step 2: Syntax Analysis
    ast = parse(tokens, filename)

    # Step 3: Semantic Analysis
    semantic_result = analyze(ast, filename)

    # Step 4: Student IR Generation
    ir_program = generate_ir(ast, semantic_result)

    return ast, semantic_result, ir_program


def compile_source_to_qbe(source, filename="<input>"):
    # Steps 1-4: Generate Student IR
    ast, semantic_result, ir_program = compile_to_ir(
        source, filename
    )

    # Step 5: Convert Student IR to QBE IL
    qbe_il = generate_qbe_il(ir_program)

    return ast, semantic_result, ir_program, qbe_il


def dump_ast_output(ast):
    return dump_ast(ast)


def dump_ir_output(ir_program):
    return dump_ir(ir_program)


def compile_to_assembly(qbe_il, output_file):
    # Step 6: Generate Assembly using QBE
    return generate_assembly(qbe_il, output_file)


def compile_to_object(assembly_file, output_file, gcc_path="gcc"):
    # Step 7: Generate Object File
    return generate_object(
        assembly_file,
        output_file,
        gcc_path
    )


def compile_to_executable(object_file, output_file, gcc_path="gcc"):
    # Step 8: Generate Executable
    return generate_executable(
        object_file,
        output_file,
        gcc_path
    )
