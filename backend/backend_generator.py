
import os
import subprocess
import shutil
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

QBE_EXECUTABLE = PROJECT_ROOT / "qbe-1.3" / ("qbe.exe" if os.name == "nt" else "qbe")


def _run_command(command, error_message):
    import shlex

    command_text = shlex.join(str(part) for part in command)

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"External tool not found: {command[0]}\\n"
            f"Command: {command_text}"
        ) from exc

    if result.returncode != 0:
        details = result.stderr.strip() or result.stdout.strip()

        raise RuntimeError(
            f"External tool failed: {command[0]}\\n"
            f"Command: {command_text}\\n"
            f"Exit status: {result.returncode}\\n"
            f"{details or error_message}"
        )

    return result


def _validate_output(path, description):
    if not path.is_file():
        raise RuntimeError(
            f"{description} was not generated."
        )

    if path.stat().st_size == 0:
        raise RuntimeError(
            f"{description} is empty."
        )


def generate_assembly(
    qbe_il,
    output_file,
    qbe_path=None,
    target="amd64_sysv"
):
    if not isinstance(qbe_il, str) or not qbe_il.strip():
        raise ValueError("QBE IL code cannot be empty.")

    if qbe_path:
        executable = Path(qbe_path)
    elif QBE_EXECUTABLE.is_file():
        executable = QBE_EXECUTABLE
    else:
        system_qbe = shutil.which("qbe")
        if system_qbe is None:
            raise FileNotFoundError(
                "QBE executable not found. Install QBE 1.3 "
                "or add it to your system PATH."
            )
        executable = Path(system_qbe)

    if not executable.is_file():
        raise FileNotFoundError(
            f"QBE executable not found: {executable}"
        )

    output_path = Path(output_file).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        dir=str(output_path.parent)
    ) as temp_dir:

        temp_dir_path = Path(temp_dir)
        input_path = temp_dir_path / "input.ssa"
        temporary_output = temp_dir_path / "output.s"

        input_path.write_text(qbe_il, encoding="utf-8")

        _run_command(
            [
                str(executable),
                "-t", target,
                "-o", str(temporary_output),
                str(input_path)
            ],
            "QBE compilation failed."
        )

        _validate_output(
            temporary_output,
            "Assembly output"
        )

        temporary_output.replace(output_path)

    return output_path


def generate_object(
    assembly_file,
    output_file,
    gcc_path="gcc"
):
    assembly_path = Path(assembly_file).resolve()

    if not assembly_path.is_file():
        raise FileNotFoundError(
            f"Assembly file not found: {assembly_path}"
        )

    output_path = Path(output_file).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        dir=str(output_path.parent)
    ) as temp_dir:

        temporary_output = Path(temp_dir) / "output.o"

        _run_command(
            [
                str(gcc_path),
                "-c",
                str(assembly_path),
                "-o",
                str(temporary_output)
            ],
            "Object file generation failed."
        )

        _validate_output(
            temporary_output,
            "Object file"
        )

        temporary_output.replace(output_path)

    return output_path


def generate_executable(
    object_file,
    output_file,
    gcc_path="gcc"
):
    object_path = Path(object_file).resolve()

    if not object_path.is_file():
        raise FileNotFoundError(
            f"Object file not found: {object_path}"
        )

    output_path = Path(output_file).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        dir=str(output_path.parent)
    ) as temp_dir:

        temporary_output = Path(temp_dir) / "program"

        _run_command(
            [
                str(gcc_path),
                "-no-pie",
                str(object_path),
                "-o",
                str(temporary_output)
            ],
            "Executable generation failed."
        )

        _validate_output(
            temporary_output,
            "Executable"
        )

        temporary_output.replace(output_path)

    return output_path
