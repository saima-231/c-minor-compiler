import subprocess
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
COMPILER = ROOT / "main.py"
TIMEOUT = 5

passed = 0
failed = 0


def run_case(name, source, should_pass):
    global passed, failed

    with tempfile.TemporaryDirectory() as temp:
        source_file = Path(temp) / "case.cm"
        source_file.write_text(source, encoding="utf-8")

        try:
            result = subprocess.run(
                [sys.executable, str(COMPILER), str(source_file), "--check"],
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
                cwd=ROOT
            )
            success = result.returncode == 0
        except subprocess.TimeoutExpired:
            success = False

    if success == should_pass:
        passed += 1
    else:
        failed += 1
        print(f"FAIL: {name}")


print("===== POSITIVE TESTS: 25 =====")

for i in range(25):
    source = f"""
    int main(void) {{
        int value{i} = {i};
        return 0;
    }}
    """
    run_case(f"positive_{i+1}", source, True)


print("===== NEGATIVE TESTS: 25 =====")

for i in range(25):
    source = f"int main(void) {{ return 0; }} {' ' * (i + 1)}@"
    run_case(f"negative_{i+1}", source, False)


print("===== MALFORMED INPUT TESTS: 100 =====")

for i in range(100):
    source = f"int main(void) {{ return 0; }} {' ' * (i + 1)}@"
    run_case(f"malformed_{i+1}", source, False)


print("===== CAPACITY TEST: 32 FUNCTIONS =====")

functions = "\n".join(
    f"int function{i}(void) {{ return {i}; }}"
    for i in range(32)
)
source = functions + "\nint main(void) { return function0(); }"
run_case("32_function_definitions", source, True)


print("===== CAPACITY TEST: 64 LOCAL DECLARATIONS =====")

declarations = "\n".join(
    f"int variable{i} = {i};"
    for i in range(64)
)
source = f"int main(void) {{ {declarations} return 0; }}"
run_case("64_local_declarations", source, True)


print("\n========== SRS TEST RESULTS ==========")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total:  {passed + failed}")

if failed:
    print("RESULT: SOME TESTS FAILED")
    sys.exit(1)

print("RESULT: ALL TESTS PASSED")
