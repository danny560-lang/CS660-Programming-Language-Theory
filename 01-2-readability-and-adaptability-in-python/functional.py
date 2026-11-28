# functional.py - Grade analysis written in a functional style.
# Annotation key:
#   STRENGTH     = a readability strength
#   WEAKNESS     = a readability weakness
#   MODIFICATION = code added for the new requirement (letter grade distribution)

from functools import reduce, partial
# WEAKNESS: partial is imported but never used, which makes a reader search
# for where it is needed.

# STRENGTH: Each calculation is a small, single-purpose function with a
# descriptive name, so the list reads like a glossary of the analysis.
# WEAKNESS: Aliasing built-ins (len -> calculate_count, sum -> calculate_sum)
# adds names a reader must learn without adding any behavior.
calculate_count = len
calculate_sum = sum
# WEAKNESS: Assigning lambdas to names goes against PEP 8 (use def instead);
# named lambdas also show up as "<lambda>" in error tracebacks.
calculate_average = lambda grades: sum(grades) / len(grades)
# WEAKNESS: reduce(max, grades) is a roundabout way to write max(grades);
# readers must mentally unpack the reduce to see what it does.
find_maximum = lambda grades: reduce(max, grades)
find_minimum = lambda grades: reduce(min, grades)

# STRENGTH: The passing rule is isolated in one named predicate, so the
# threshold only needs to change in one place.
is_passing = lambda grade: grade >= 70
count_passing = lambda grades: len(list(filter(is_passing, grades)))
calculate_pass_rate = lambda grades: (count_passing(grades) / len(grades)) * 100

# MODIFICATION: Pure functions for the letter grade distribution. Because each
# function has no side effects, they could be added without touching any
# existing calculation.
def to_letter(grade):
    if grade >= 90:
        return "A"
    if grade >= 80:
        return "B"
    if grade >= 70:
        return "C"
    if grade >= 60:
        return "D"
    return "F"

def letter_distribution(grades):
    letters = list(map(to_letter, grades))
    return {letter: letters.count(letter) for letter in "ABCDF"}

def format_distribution(grades):
    lines = [f"  {letter}: {amount}" for letter, amount in letter_distribution(grades).items()]
    return "Letter grade distribution:\n" + "\n".join(lines)

# STRENGTH: The report is data - a list of functions - so adding a report line
# is just adding one entry to this list.
def create_analysis_functions():
    return [
        lambda grades: f"Total students: {calculate_count(grades)}",
        lambda grades: f"Average grade: {calculate_average(grades):.1f}",
        lambda grades: f"Highest grade: {find_maximum(grades)}",
        lambda grades: f"Lowest grade: {find_minimum(grades)}",
        lambda grades: f"Pass rate: {calculate_pass_rate(grades):.1f}%",
        # MODIFICATION: The new section plugs in as one more report function.
        format_distribution,
    ]

def generate_report(grades):
    analysis_functions = create_analysis_functions()
    # WEAKNESS: list(map(lambda ...)) is harder to read than a simple list
    # comprehension such as [func(grades) for func in analysis_functions].
    return list(map(lambda func: func(grades), analysis_functions))

# STRENGTH: Printing is separated from calculation, so generate_report stays
# pure and can be tested without capturing console output.
def print_report(report_lines):
    print("Grade Analysis Results:")
    # WEAKNESS: Using map() only for its side effect (printing) builds a
    # throwaway list of None values; a for-loop states the intent more clearly.
    list(map(print, report_lines))

def analyze_grades():
    grades = [85, 92, 78, 96, 88, 73, 91, 87, 94, 82]
    report = generate_report(grades)
    print_report(report)

if __name__ == "__main__":
    analyze_grades()
