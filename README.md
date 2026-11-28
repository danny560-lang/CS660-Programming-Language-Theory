# CS 660 – Advanced Programming Language Theory

My coursework from SNHU's graduate **CS 660 Advanced Programming Language Theory** course (Sep–Nov 2026). Each folder holds the files I submitted for one assignment.

| Assignment | What's in it |
|---|---|
| [01-2 Readability and Adaptability](01-2-readability-and-adaptability-in-python) | One problem written in imperative, object-oriented and functional Python, with an analysis |
| [01-3 Paper](01-3-paper-obsolete-languages-fortran) | The design decisions behind obsolete languages (Fortran) |
| [02-2 Parsing Arithmetic Expressions](02-2-parsing-arithmetic-expressions) | **Recursive-descent interpreter** built from a BNF/EBNF grammar, with a parse tree diagram |
| [03-1 Typing and Scoping](03-1-typing-and-scoping) | Dynamic typing, lexical scope and a simulated **dynamic scoping** call-frame stack |
| [03-2 Paper](03-2-paper-variable-binding) | Variable binding and software maintainability |
| [04-2 Recursive and Functional Problem Solving](04-2-recursive-and-functional-problem-solving) | Recursion, functional programming and exception handling over a nested astronomy catalog |
| [05-2 Programming Paradigms in Practice](05-2-programming-paradigms-in-practice) | The same algorithm in three paradigms, with a comparison paper |
| [06-1 Concurrent Memory Modeling](06-1-concurrent-memory-modeling) | JVM stack and heap memory diagram for a recursive Fibonacci program |
| [06-2 Simulating Memory Allocation](06-2-simulating-memory-allocation) | **Mark-and-sweep garbage collector simulation**: worker threads allocate and share objects while a collector thread stops the world, marks reachable objects and sweeps the rest |
| [06-3 Paper](06-3-paper-memory-management-go-vs-rust) | Memory management in Go vs Rust |
| [07-2 Runtime Behavior](07-2-runtime-behavior-heap-dfs-search) | **Heap + depth-first search** record lookup, with earlier iterations, unit tests, boundary data, a benchmark and a paper |
| [07-3 Comparative Language Analysis](07-3-comparative-language-analysis) | Python vs R for healthcare analytics |
| [08-1 DSL Design Proposal](08-1-paper-dsl-design-proposal) | ShapeCSV, a domain-specific language for reshaping CSV data |
| [08-2 DSL Architecture](08-2-dsl-architecture-and-control-flow) | ShapeCSV architecture and control-flow diagram, with a reflection |
| [09-1 Project](09-1-project-modernizing-legacy-systems) | Inventory system modernization proposal |
| [10-1 Journal](10-1-journal-language-logic-and-learning) | Language, logic and learning |

**Tech:** Python, Java, threading

## Running the code
```
python 02-2-parsing-arithmetic-expressions/parser.py
python 06-2-simulating-memory-allocation/memory_sim.py
cd 07-2-runtime-behavior-heap-dfs-search && python -m unittest src/test_heap_dfs_search.py -v
```
Some of the heap + DFS tests need the course's five "Module 8 Data Set" files in `07-2-runtime-behavior-heap-dfs-search/data/`. They aren't included here because of their size.
