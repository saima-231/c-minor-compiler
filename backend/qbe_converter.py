
import re

from ir.ir_nodes import (
    IRProgram,
    IRConstant,
    IRVariable,
    IRTemporary,
    IRLabel,
    IRMove,
    IRUnary,
    IRBinary,
    IRCompare,
    IRCall,
    IRJump,
    IRBranch,
    IRReturn,
)


class QBEConversionError(Exception):
    """Raised when Student IR cannot be converted to QBE IL."""
    pass


class QBEConverter:

    BINARY_OPERATORS = {
        "+": "add",
        "-": "sub",
        "*": "mul",
        "/": "div",
        "%": "rem",
    }

    COMPARISON_OPERATORS = {
        "==": "ceqw",
        "!=": "cnew",
        "<": "csltw",
        "<=": "cslew",
        ">": "csgtw",
        ">=": "csgew",
    }

    def __init__(self):
        self.output = []
        self.value_count = 0
        self.slots = {}
        self.terminated = False

    def new_value(self):
        name = f"%v{self.value_count}"
        self.value_count += 1
        return name

    def label_name(self, name):
        return re.sub(r"[^a-zA-Z0-9_]", "_", name)

    def slot_key(self, operand):
        if isinstance(operand, IRVariable):
            return ("variable", operand.symbol_id)

        if isinstance(operand, IRTemporary):
            return ("temporary", operand.name)

        return None

    def collect_operand(self, operand):
        key = self.slot_key(operand)

        if key is not None and key not in self.slots:
            self.slots[key] = f"%slot{len(self.slots)}"

    def collect_function_slots(self, function):

        for parameter in function.parameters:
            self.collect_operand(parameter)

        for instruction in function.instructions:

            if isinstance(instruction, IRMove):
                self.collect_operand(instruction.destination)
                self.collect_operand(instruction.source)

            elif isinstance(instruction, IRUnary):
                self.collect_operand(instruction.destination)
                self.collect_operand(instruction.operand)

            elif isinstance(instruction, (IRBinary, IRCompare)):
                self.collect_operand(instruction.destination)
                self.collect_operand(instruction.left)
                self.collect_operand(instruction.right)

            elif isinstance(instruction, IRCall):
                self.collect_operand(instruction.destination)

                for argument in instruction.arguments:
                    self.collect_operand(argument)

            elif isinstance(instruction, IRBranch):
                self.collect_operand(instruction.condition)

            elif isinstance(instruction, IRReturn):
                self.collect_operand(instruction.value)

    def load_operand(self, operand):

        if isinstance(operand, IRConstant):
            return str(operand.value)

        key = self.slot_key(operand)

        if key is None or key not in self.slots:
            raise QBEConversionError(
                f"Unknown operand: {operand}"
            )

        result = self.new_value()

        self.output.append(
            f"    {result} =w loadw {self.slots[key]}"
        )

        return result

    def store_operand(self, destination, value):

        key = self.slot_key(destination)

        if key is None or key not in self.slots:
            raise QBEConversionError(
                f"Invalid destination: {destination}"
            )

        self.output.append(
            f"    storew {value}, {self.slots[key]}"
        )

    def convert_instruction(self, instruction):

        # FIX: Ignore unreachable instructions after a terminator.
        # A new label starts a new basic block.
        if self.terminated and not isinstance(instruction, IRLabel):
            return

        if isinstance(instruction, IRLabel):

            label = self.label_name(instruction.name)

            if not self.terminated:
                self.output.append(f"    jmp @{label}")

            self.output.append(f"@{label}")
            self.terminated = False
            return

        if isinstance(instruction, IRMove):
            value = self.load_operand(instruction.source)
            self.store_operand(instruction.destination, value)
            return

        if isinstance(instruction, IRUnary):

            if instruction.operator != "-":
                raise QBEConversionError(
                    f"Unsupported unary operator: {instruction.operator}"
                )

            operand = self.load_operand(instruction.operand)
            result = self.new_value()

            self.output.append(
                f"    {result} =w neg {operand}"
            )

            self.store_operand(instruction.destination, result)
            return

        if isinstance(instruction, (IRBinary, IRCompare)):

            if isinstance(instruction, IRBinary):
                operators = self.BINARY_OPERATORS
            else:
                operators = self.COMPARISON_OPERATORS

            operator = operators.get(instruction.operator)

            if operator is None:
                raise QBEConversionError(
                    f"Unsupported operator: {instruction.operator}"
                )

            left = self.load_operand(instruction.left)
            right = self.load_operand(instruction.right)

            result = self.new_value()

            self.output.append(
                f"    {result} =w {operator} {left}, {right}"
            )

            self.store_operand(instruction.destination, result)
            return

        if isinstance(instruction, IRCall):

            arguments = []

            for argument in instruction.arguments:
                value = self.load_operand(argument)
                arguments.append(f"w {value}")

            function_name = self.label_name(
                instruction.function_name
            )

            call = (
                f"call ${function_name}"
                f"({', '.join(arguments)})"
            )

            if instruction.destination is None:
                self.output.append(f"    {call}")

            else:
                result = self.new_value()

                self.output.append(
                    f"    {result} =w {call}"
                )

                self.store_operand(
                    instruction.destination,
                    result,
                )

            return

        if isinstance(instruction, IRJump):

            target = self.label_name(instruction.target)

            self.output.append(f"    jmp @{target}")
            self.terminated = True
            return

        if isinstance(instruction, IRBranch):

            condition = self.load_operand(
                instruction.condition
            )

            true_label = self.label_name(
                instruction.true_label
            )

            false_label = self.label_name(
                instruction.false_label
            )

            self.output.append(
                f"    jnz {condition}, "
                f"@{true_label}, @{false_label}"
            )

            self.terminated = True
            return

        if isinstance(instruction, IRReturn):

            if instruction.value is None:
                self.output.append("    ret")
            else:
                value = self.load_operand(instruction.value)
                self.output.append(f"    ret {value}")

            self.terminated = True
            return

        raise QBEConversionError(
            f"Unsupported instruction: "
            f"{type(instruction).__name__}"
        )

    def convert_function(self, function):

        self.output = []
        self.value_count = 0
        self.slots = {}
        self.terminated = False

        self.collect_function_slots(function)

        function_name = self.label_name(function.name)

        parameters = []

        for index, parameter in enumerate(function.parameters):
            parameters.append(f"w %arg{index}")

        if function.return_type == "int":
            signature = (
                f"export function w ${function_name}"
                f"({', '.join(parameters)}) {{"
            )
        elif function.return_type == "void":
            signature = (
                f"export function ${function_name}"
                f"({', '.join(parameters)}) {{"
            )
        else:
            raise QBEConversionError(
                f"Unsupported return type: {function.return_type}"
            )

        self.output.append(signature)
        self.output.append("@start")

        for slot in self.slots.values():
            self.output.append(
                f"    {slot} =l alloc4 4"
            )

        for index, parameter in enumerate(function.parameters):
            self.store_operand(
                parameter,
                f"%arg{index}",
            )

        for instruction in function.instructions:
            self.convert_instruction(instruction)

        if not self.terminated:
            if function.return_type == "void":
                self.output.append("    ret")
            else:
                raise QBEConversionError(
                    f"Function '{function.name}' "
                    "does not end with a return instruction."
                )

        self.output.append("}")
        self.output.append("")

        return "\n".join(self.output)

    def convert(self, program):

        if not isinstance(program, IRProgram):
            raise TypeError(
                "convert() expects an IRProgram."
            )

        functions = []

        for function in program.functions:
            functions.append(
                self.convert_function(function)
            )

        return "\n".join(functions)


def generate_qbe_il(program):
    converter = QBEConverter()
    return converter.convert(program)
