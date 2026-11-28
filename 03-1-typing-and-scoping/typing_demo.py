"""
Module Three Activity - Part One: Typing Behavior in Code

Language: Python 3
Type system: DYNAMIC and STRONG
  - Dynamic: a variable name has no fixed type. Types belong to the VALUES,
    and they are checked by the interpreter only when a line actually runs.
  - Strong: Python will not silently convert between unrelated types
    (e.g. it will not turn 5 into "5" to make "Total: " + 5 work).
    A mismatch raises a TypeError instead of guessing.

Run normally:        python typing_demo.py
Run and let one mismatch crash the program (to see the raw traceback):
                     python typing_demo.py --crash
"""

import sys


# ---------------------------------------------------------------------------
# 1. Identifying the type system: one name, many types over its lifetime
# ---------------------------------------------------------------------------
def show_dynamic_binding():
    value = 42                       # value -> int
    print(f"  value = {value!r:<12} type: {type(value).__name__}")
    value = "forty-two"              # same name rebound to a str: legal in Python
    print(f"  value = {value!r:<12} type: {type(value).__name__}")
    value = [4, 2]                   # ...and now a list. No declaration needed.
    print(f"  value = {value!r:<12} type: {type(value).__name__}")


# A function with type HINTS. Hints document intent, but the interpreter
# does NOT enforce them at runtime. Only an external checker (mypy, pyright)
# reads them before the program runs.
def area(width: float, height: float) -> float:
    return width * height


# A function containing a type bug that is never called. Python compiles it
# to bytecode without complaint, because types are not checked until runtime.
def latent_bug():
    return "Count: " + 10            # would raise TypeError IF it ever ran


# ---------------------------------------------------------------------------
# 2. Modified code: deliberate type mismatches
# ---------------------------------------------------------------------------
# Each mismatch is wrapped in a lambda so we can run it inside try/except
# and report exactly what the interpreter does, then keep going.
MISMATCHES = [
    ("str + int",                   lambda: "Total: " + 5),
    ("int + list",                  lambda: 10 + [1, 2]),
    ("len() of an int",             lambda: len(12345)),
    ("index a str with a str",      lambda: "hello"["0"]),
    ("int method called on a str",  lambda: "255".bit_length()),
    ("int('abc') bad value",        lambda: int("abc")),
    # This one does NOT raise: str * int is a legal operation (repetition),
    # so the wrong type silently produces a wrong answer.
    ("area(3, '4') ignores hints",  lambda: area(3, "4")),
]


def run_mismatches():
    for label, action in MISMATCHES:
        try:
            result = action()
            print(f"  {label:<30} NO ERROR -> returned {result!r}  (silent logic bug!)")
        except (TypeError, AttributeError, ValueError) as err:
            print(f"  {label:<30} {type(err).__name__}: {err}")


# ---------------------------------------------------------------------------
# 4. Corrected code: same intent, types made to agree explicitly
# ---------------------------------------------------------------------------
def checked_area(width: float, height: float) -> float:
    """area() with a runtime guard, since hints alone are not enforced."""
    for name, arg in (("width", width), ("height", height)):
        if not isinstance(arg, (int, float)):
            raise TypeError(f"{name} must be a number, got {type(arg).__name__}")
    return width * height


CORRECTIONS = [
    ("'Total: ' + str(5)",          lambda: "Total: " + str(5)),
    ("f-string formatting",         lambda: f"Total: {5}"),
    ("10 + sum([1, 2])",            lambda: 10 + sum([1, 2])),
    ("[10] + [1, 2]",               lambda: [10] + [1, 2]),
    ("len(str(12345))",             lambda: len(str(12345))),
    ("'hello'[int('0')]",           lambda: "hello"[int("0")]),
    ("int('255').bit_length()",     lambda: int("255").bit_length()),
    ("int('123') valid value",      lambda: int("123")),
    ("area(3, float('4'))",         lambda: area(3, float("4"))),
]


def run_corrections():
    for label, action in CORRECTIONS:
        print(f"  {label:<30} -> {action()!r}")
    # The guarded version turns the silent bug into a clear, early error.
    try:
        checked_area(3, "4")
    except TypeError as err:
        label = "checked_area(3, '4')"
        print(f"  {label:<30} TypeError caught early: {err}")


# ---------------------------------------------------------------------------
# 5. Runtime vs compile time
# ---------------------------------------------------------------------------
def runtime_vs_compile_time():
    # compile() turns source into bytecode, Python's "compile" step.
    source = 'def f():\n    return "Count: " + 10\n'
    compile(source, "<demo>", "exec")
    print("  compile() of code with a type bug: succeeded, no error reported")
    print("  latent_bug() is defined in this file and the program loaded fine")
    try:
        latent_bug()
    except TypeError as err:
        print(f"  calling latent_bug() at runtime -> TypeError: {err}")
    # A SYNTAX error, by contrast, IS caught at compile time.
    try:
        compile("x = = 5", "<demo>", "exec")
    except SyntaxError as err:
        print(f"  compile() of a syntax error -> SyntaxError: {err.msg}")


if __name__ == "__main__":
    print("=== 1. Type system: dynamic binding ===")
    show_dynamic_binding()

    print("\n=== 2-3. Type mismatches and interpreter behavior ===")
    run_mismatches()

    print("\n=== 4. Corrected code ===")
    run_corrections()

    print("\n=== 5. Runtime vs compile time ===")
    runtime_vs_compile_time()

    if "--crash" in sys.argv:
        print("\n=== Uncaught mismatch (program stops here) ===")
        print("Total: " + 5)
        print("This line never runs.")
