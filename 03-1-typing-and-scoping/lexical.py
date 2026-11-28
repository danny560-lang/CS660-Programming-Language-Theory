"""
Module Three Activity - Part Two: Scope Resolution in Nested Functions

Part A (example_1 .. example_5): Python's real rule, LEXICAL (static) scoping.
    A free variable is resolved by where the function is WRITTEN in the source,
    following the LEGB chain: Local -> Enclosing -> Global -> Built-in.

Part B (*_dynamic functions): a SIMULATION of DYNAMIC scoping.
    A free variable is resolved by who CALLED the function at runtime: search
    the current function, then its caller, then the caller's caller, and so
    on up the call stack. Python does not support this natively, so
    dynamic_lookup() walks the interpreter's call-stack frames by hand.
"""

import sys


# ===========================================================================
# PART A: LEXICAL SCOPING (Python's actual behavior)
# ===========================================================================

def example_1():
    x = "outer"                          # x is local to example_1

    def inner():
        # TRACE: x is not local to inner -> check the ENCLOSING function in the
        # source text (example_1) -> found x = "outer"
        print(f"Inner sees: {x}")

    inner()                              # prints "outer"
    print(f"Outer has: {x}")             # x is local here -> "outer"


def example_2():
    x = 10                               # example_2's x

    def middle():
        x = 20                           # NEW local x in middle; shadows the 10

        def inner():
            # TRACE: not local to inner -> nearest enclosing scope in the
            # source is middle -> x = 20 (example_2's 10 is never reached)
            print(f"Inner sees: {x}")

        inner()                          # prints 20
        print(f"Middle has: {x}")        # middle's own local -> 20

    middle()
    print(f"Outer has: {x}")             # example_2's local was never changed -> 10


def example_3():
    count = 0                            # count lives in example_3's scope

    def increment():
        nonlocal count                   # TRACE: bind to the ENCLOSING count
        count += 1                       # (example_3's), not a new local
        return count

    def get_counter():
        def counter():
            # TRACE: increment is not local to counter or get_counter ->
            # found in example_3. The closure keeps that link even after
            # get_counter has returned.
            return increment()
        return counter

    my_counter = get_counter()
    print(my_counter())                  # count 0 -> 1, prints 1
    print(my_counter())                  # count 1 -> 2, prints 2
    print(count)                         # same shared variable -> 2


def example_4():
    name = "global"                      # local to example_4 (labelled "global")

    def outer():
        name = "outer"                   # new local in outer; shadows example_4's

        def inner():
            name = "inner"               # new local in inner; shadows outer's
            print(f"Inner: {name}")      # TRACE: found locally -> "inner"

        inner()
        print(f"Outer: {name}")          # TRACE: outer's own local -> "outer"

    outer()
    print(f"Global: {name}")             # TRACE: example_4's local -> "global"


# ---- Added example: where lexical and dynamic scoping diverge ---------
def example_5():
    x = "defined-here"                   # x local to example_5

    def show():
        # Lookup of x is fixed by where show() is WRITTEN:
        # Local to show? no -> Enclosing example_5? yes -> "defined-here"
        print(f"show sees: {x}")

    def caller():
        x = "caller's x"                 # local to caller; invisible to show()
        show()                           # -> still "defined-here"

    caller()
    show()                               # -> "defined-here"


# ===========================================================================
# PART B: SIMULATED DYNAMIC SCOPING
# ===========================================================================

def dynamic_lookup(name):
    """Resolve `name` the way a dynamically scoped language would.

    Start in the frame of the function that asked, and if the name is not
    defined there, move to the frame that CALLED it (f_back), then to that
    frame's caller, and so on. The first frame that defines the name wins.
    Where the asking function was written in the source is irrelevant.
    """
    frame = sys._getframe(1)             # frame of the function calling us
    while frame is not None:
        if name in frame.f_locals:
            return frame.f_locals[name]
        frame = frame.f_back             # step one level up the CALL stack
    raise NameError(f"'{name}' is not bound anywhere on the call stack")


def example_1_dynamic():
    x = "outer"

    def inner():
        # TRACE: inner has no x -> its CALLER is example_1_dynamic -> "outer"
        print(f"Inner sees: {dynamic_lookup('x')}")

    inner()                              # "outer" (same as lexical)
    print(f"Outer has: {dynamic_lookup('x')}")


def example_2_dynamic():
    x = 10

    def middle():
        x = 20

        def inner():
            # TRACE: inner has no x -> caller is middle -> x = 20
            print(f"Inner sees: {dynamic_lookup('x')}")

        inner()                          # 20 (same as lexical: caller == encloser)
        print(f"Middle has: {dynamic_lookup('x')}")   # own local -> 20

    middle()
    print(f"Outer has: {dynamic_lookup('x')}")         # own local -> 10


def example_4_dynamic():
    name = "global"

    def outer():
        name = "outer"

        def inner():
            name = "inner"
            # TRACE: inner's own frame defines name -> "inner"
            print(f"Inner: {dynamic_lookup('name')}")

        inner()
        print(f"Outer: {dynamic_lookup('name')}")      # own frame -> "outer"

    outer()
    print(f"Global: {dynamic_lookup('name')}")         # own frame -> "global"


def example_5_dynamic():
    x = "defined-here"

    def show():
        # Lookup of x depends on who CALLED show(), not where it is written.
        print(f"show sees: {dynamic_lookup('x')}")

    def caller():
        x = "caller's x"
        # TRACE: show has no x -> caller is caller() -> x = "caller's x"
        show()                           # -> "caller's x"   (DIFFERS from lexical)

    caller()
    # TRACE: show has no x -> caller is example_5_dynamic -> "defined-here"
    show()                               # -> "defined-here"


# ---- Added example: why dynamic scoping was ever useful ------------------
def emit(message):
    # TRACE: emit never defines level, so it uses whichever caller on the
    # stack most recently bound it. It is defined at module level, so under
    # Python's lexical rules it could never see a caller's local variables.
    print(f"  [{dynamic_lookup('level')}] {message}")


def handle_request():
    level = "DEBUG"                      # temporarily override for callees
    emit("handling request")             # -> [DEBUG]


def startup():
    level = "INFO"
    emit("starting up")                  # -> [INFO]
    handle_request()                     # handle_request's binding wins
    emit("back in startup")              # -> [INFO] again; override is gone


if __name__ == "__main__":
    print("################ LEXICAL SCOPING ################")
    print("Example 1:")
    example_1()

    print("\nExample 2:")
    example_2()

    print("\nExample 3:")
    example_3()

    print("\nExample 4:")
    example_4()

    print("\nExample 5:")
    example_5()

    print("\n########## SIMULATED DYNAMIC SCOPING ##########")
    print("Example 1 (dynamic):")
    example_1_dynamic()

    print("\nExample 2 (dynamic):")
    example_2_dynamic()

    print("\nExample 4 (dynamic):")
    example_4_dynamic()

    print("\nExample 5 (dynamic):")
    example_5_dynamic()

    print("\nExample 6 (dynamic): caller-controlled setting")
    startup()
