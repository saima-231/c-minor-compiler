import subprocess
import tempfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMPILER = ROOT / "main.py"
TIMEOUT = 5

passed = 0
failed = 0
seen = set()


def run_case(name, source, expected=True):
    global passed, failed

    if source in seen:
        failed += 1
        print(f"FAIL: Duplicate input: {name}")
        return

    seen.add(source)

    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "case.cm"
        path.write_text(source, encoding="utf-8")

        try:
            result = subprocess.run(
                [sys.executable, str(COMPILER), str(path), "--check"],
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
                cwd=ROOT
            )
            success = result.returncode == 0
        except subprocess.TimeoutExpired:
            success = False

    if success == expected:
        passed += 1
    else:
        failed += 1
        print(f"FAIL: {name}")


positive = [
    "int main(void) { return 0; }",
    "int main(void) { return 10; }",
    "int main(void) { int x = 5; return x; }",
    "int main(void) { int x = 5 + 3; return x; }",
    "int main(void) { int x = 8 - 3; return x; }",
    "int main(void) { int x = 4 * 2; return x; }",
    "int main(void) { int x = 8 / 2; return x; }",
    "int main(void) { int x = 9 % 2; return x; }",
    "int main(void) { if (1) { return 1; } else { return 0; } return 2; }",
    "int main(void) { int x = 0; while (x < 3) x = x + 1; return x; }",
    "int main(void) { int x = 0; for (x = 0; x < 3; x = x + 1) { } return x; }",
    "int add(int a, int b) { return a+b; } int main(void) { return add(2,3); }",
    "int square(int x); int square(int x) { return x*x; } int main(void) { return square(3); }",
    "int fact(int n) { if (n < 2) return 1; return n * fact(n-1); } int main(void) { return fact(5); }",
    "void helper(void) { return; } int main(void) { helper(); return 0; }",
    "int zero(void) { return 0; } int main(void) { return zero(); }",
    "int main(void) { int x = 1; { int y = 2; x = x + y; } return x; }",
    "int main(void) { int x = 0; while (x < 5) { x = x + 1; if (x == 3) break; } return x; }",
    "int main(void) { int x = 0; for (int i = 0; i < 3; i = i + 1) { continue; } return x; }",
    "int main(void) { int a = 1; int b = 2; a = b = 3; return a; }",
    "int main(void) { int x = 1; if (x && 1) return 0; return 1; }",
    "int main(void) { int x = 1; if (x || 0) return 0; return 1; }",
    "int main(void) { int x = 2; if (x >= 2) return 0; return 1; }",
    "int first(void) { return 1; } int second(void) { return 2; } int main(void) { return first()+second(); }",
    "int sum(int a,int b,int c,int d,int e,int f) { return a+b+c+d+e+f; } int main(void) { return sum(1,2,3,4,5,6); }"
]

negative = [
    "int main(void) { return 0 }",
    "int main(void) { return (0; }",
    "int main(void) { return 0;",
    "int main(void { return 0; }",
    "int main(void) return 0; }",
    "int main(void) { return +; }",
    "int main(void) { int = 5; return 0; }",
    "int main(void) { int x = ; return 0; }",
    "int main(void) { if (1 { return 0; } }",
    "int main(void) { while (1 { return 0; } }",
    "int main(void) { for (;;) return 0 }",
    "int main(void) { break; return 0; }",
    "int main(void) { continue; return 0; }",
    "int main(void) { int x = missing; return 0; }",
    "int main(void) { int x = 1; int x = 2; return 0; }",
    "int main(void) { return unknown(); }",
    "int main(void) { return add(1); }",
    "int main(void) { return; }",
    "int main(void) { return (1 + ); }",
    "int main(void) { return 1 2; }",
    "int main(void) { @ return 0; }",
    "int main() { return 0; }",
    "int main(void) { return 0; } int main(void) { return 1; }",
    "int global = 5; int main(void) { return 0; }",
    "int main(void) { int x = 0; if (x) { return 0; }"
]

print("===== POSITIVE TESTS: 25 =====")
for i, source in enumerate(positive, 1):
    run_case(f"positive_{i}", source, True)

print("\n===== NEGATIVE TESTS: 25 =====")
for i, source in enumerate(negative, 1):
    run_case(f"negative_{i}", source, False)

print("\n===== MALFORMED INPUT TESTS: 100 =====")

malformed_generators = [
    lambda i: f"int main(void) {{ @ return {i}; }}",
    lambda i: f"int main(void) {{ return {i} }}",
    lambda i: f"int main(void) {{ int x{i} = ; return 0; }}",
    lambda i: f"int main(void) {{ if ({i} return 0; }}",
    lambda i: f"int main(void) {{ return missing{i}; }}",
    lambda i: f"int main(void) {{ int x{i} = 1; int x{i} = 2; return 0; }}",
    lambda i: f"int main(void) {{ return unknown{i}(); }}",
    lambda i: f"int main(void) {{ break; return {i}; }}",
    lambda i: f"int main(void) {{ continue; return {i}; }}",
    lambda i: f"int function{i}(int a, int b, int c, int d, int e, int f, int g) {{ return a; }} int main(void) {{ return 0; }}"
]

for category, generator in enumerate(malformed_generators, 1):
    for variation in range(10):
        i = (category - 1) * 10 + variation + 1
        run_case(f"malformed_{i}", generator(i), False)

print("\n===== CAPACITY TEST: 32 FUNCTIONS =====")
functions = "\n".join(
    f"int function{i}(void) {{ return {i}; }}"
    for i in range(32)
)
run_case(
    "32_functions",
    functions + "\nint main(void) { return function0(); }",
    True
)

print("\n===== CAPACITY TEST: 64 LOCAL DECLARATIONS =====")
declarations = "\n".join(
    f"int variable{i} = {i};"
    for i in range(64)
)
run_case(
    "64_local_declarations",
    f"int main(void) {{ {declarations} return 0; }}",
    True
)

print("\n========== SRS TEST RESULTS ==========")
print(f"Unique inputs: {len(seen)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total: {passed + failed}")

if failed:
    print("RESULT: SOME TESTS FAILED")
    sys.exit(1)

print("RESULT: ALL TESTS PASSED")
