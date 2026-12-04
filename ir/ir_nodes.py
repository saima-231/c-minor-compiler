
from dataclasses import dataclass, field


# ==========================================
# IR OPERANDS
# ==========================================

@dataclass(frozen=True)
class IRConstant:
    value: int


@dataclass(frozen=True)
class IRVariable:
    name: str
    symbol_id: str


@dataclass(frozen=True)
class IRTemporary:
    name: str


# ==========================================
# BASE INSTRUCTION
# ==========================================

class IRInstruction:
    pass


# ==========================================
# INSTRUCTIONS
# ==========================================

@dataclass
class IRLabel(IRInstruction):
    name: str


@dataclass
class IRMove(IRInstruction):
    destination: object
    source: object


@dataclass
class IRUnary(IRInstruction):
    destination: IRTemporary
    operator: str
    operand: object


@dataclass
class IRBinary(IRInstruction):
    destination: IRTemporary
    left: object
    operator: str
    right: object


@dataclass
class IRCompare(IRInstruction):
    destination: IRTemporary
    left: object
    operator: str
    right: object


@dataclass
class IRCall(IRInstruction):
    destination: object
    function_name: str
    arguments: list = field(default_factory=list)


@dataclass
class IRJump(IRInstruction):
    target: str


@dataclass
class IRBranch(IRInstruction):
    condition: object
    true_label: str
    false_label: str


@dataclass
class IRReturn(IRInstruction):
    value: object = None


# ==========================================
# FUNCTION AND PROGRAM
# ==========================================

@dataclass
class IRFunction:
    name: str
    return_type: str
    parameters: list = field(default_factory=list)
    instructions: list = field(default_factory=list)


@dataclass
class IRProgram:
    functions: list = field(default_factory=list)


def format_operand(value):
    if isinstance(value, IRConstant):
        return str(value.value)

    if isinstance(value, IRVariable):
        return f"{value.name}#{value.symbol_id}"

    if isinstance(value, IRTemporary):
        return f"%{value.name}"

    if value is None:
        return "void"

    raise ValueError(f"Unsupported IR operand: {type(value).__name__}")


def format_instruction(instruction):
    if isinstance(instruction, IRLabel):
        return f"{instruction.name}:"

    if isinstance(instruction, IRMove):
        return (
            f"{format_operand(instruction.destination)} = "
            f"{format_operand(instruction.source)}"
        )

    if isinstance(instruction, IRUnary):
        return (
            f"{format_operand(instruction.destination)} = "
            f"{instruction.operator}{format_operand(instruction.operand)}"
        )

    if isinstance(instruction, IRBinary):
        return (
            f"{format_operand(instruction.destination)} = "
            f"{format_operand(instruction.left)} "
            f"{instruction.operator} "
            f"{format_operand(instruction.right)}"
        )

    if isinstance(instruction, IRCompare):
        return (
            f"{format_operand(instruction.destination)} = "
            f"{format_operand(instruction.left)} "
            f"{instruction.operator} "
            f"{format_operand(instruction.right)}"
        )

    if isinstance(instruction, IRCall):
        arguments = ", ".join(
            format_operand(arg) for arg in instruction.arguments
        )
        call_text = f"call {instruction.function_name}({arguments})"

        if instruction.destination is None:
            return call_text

        return f"{format_operand(instruction.destination)} = {call_text}"

    if isinstance(instruction, IRJump):
        return f"jump {instruction.target}"

    if isinstance(instruction, IRBranch):
        return (
            f"branch {format_operand(instruction.condition)} "
            f"? {instruction.true_label} : {instruction.false_label}"
        )

    if isinstance(instruction, IRReturn):
        if instruction.value is None:
            return "return"

        return f"return {format_operand(instruction.value)}"

    raise ValueError(
        f"Unsupported IR instruction: {type(instruction).__name__}"
    )


def dump_ir(program):
    if not isinstance(program, IRProgram):
        raise TypeError("dump_ir() expects an IRProgram.")

    output = []

    for function in program.functions:
        parameters = ", ".join(
            format_operand(parameter)
            for parameter in function.parameters
        )

        output.append(
            f"function {function.return_type} "
            f"{function.name}({parameters})"
        )

        for instruction in function.instructions:
            output.append(f"    {format_instruction(instruction)}")

        output.append("end")
        output.append("")

    return "\n".join(output).rstrip() + "\n"
