
import subprocess
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

QBE_EXECUTABLE = PROJECT_ROOT / "qbe-1.3" / "qbe.exe"


def generate_assembly(
    qbe_il,
    output_file,
    qbe_path=None,
    target="amd64_sysv"
):
    if not isinstance(qbe_il, str) or not qbe_il.strip():
        raise ValueError("QBE IL code cannot be empty.")

    executable = Path(qbe_path) if qbe_path else QBE_EXECUTABLE

    if not executable.exists():
        raise FileNotFoundError(
            f"QBE executable not found: {executable}"
        )

    output_path = Path(output_file).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = Path(temp_dir) / "input.ssa"
        input_path.write_text(qbe_il, encoding="utf-8")

        result = subprocess.run(
            [
                str(executable),
                "-t", target,
                "-o", str(output_path),
                str(input_path)
            ],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr or "QBE compilation failed."
            )

    return output_path
