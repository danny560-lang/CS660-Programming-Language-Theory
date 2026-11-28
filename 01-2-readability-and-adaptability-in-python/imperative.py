# imperative.py - Grade analysis written in an imperative style.
# Annotation key:
#   STRENGTH     = a readability strength
#   WEAKNESS     = a readability weakness
#   MODIFICATION = code added for the new requirement (letter grade distribution)

def analyze_grades():
    # WEAKNESS: The data is hard-coded inside the function, so the analysis
    # can't be reused on a different list without editing this function.
    grades = [85, 92, 78, 96, 88, 73, 91, 87, 94, 82]

    # STRENGTH: Every piece of state is declared up front with a descriptive
    # name, so a reader knows exactly what will be tracked before the loop.
    total = 0
    count = 0
    # WEAKNESS: Seeding with grades[0] assumes the list is not empty; an empty
    # list would raise an IndexError here with no helpful message.
    highest = grades[0]
    lowest = grades[0]
    passing_count = 0

    # MODIFICATION: New counters for the letter grade distribution.
    letter_counts = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}

    # STRENGTH: A single, explicit for-loop. Control flow reads top to bottom,
    # and it is easy to trace in a debugger one step at a time.
    for grade in grades:
        total += grade
        # WEAKNESS: count is maintained manually even though len(grades)
        # already gives this value; extra state means extra room for bugs.
        count += 1

        if grade > highest:
            highest = grade

        if grade < lowest:
            lowest = grade

        # WEAKNESS: 70 is a "magic number" with no name explaining that it is
        # the passing threshold.
        if grade >= 70:
            passing_count += 1

        # MODIFICATION: Letter grade logic had to be placed inside the same
        # loop, making one block responsible for six different calculations.
        if grade >= 90:
            letter_counts["A"] += 1
        elif grade >= 80:
            letter_counts["B"] += 1
        elif grade >= 70:
            letter_counts["C"] += 1
        elif grade >= 60:
            letter_counts["D"] += 1
        else:
            letter_counts["F"] += 1

    average = total / count
    pass_rate = (passing_count / count) * 100

    # WEAKNESS: Calculation and printing are mixed in one function, so the
    # results can't be returned, tested, or displayed in a different format.
    # STRENGTH: The output block is simple and mirrors the report layout.
    print("Grade Analysis Results:")
    print(f"Total students: {count}")
    print(f"Average grade: {average:.1f}")
    print(f"Highest grade: {highest}")
    print(f"Lowest grade: {lowest}")
    print(f"Pass rate: {pass_rate:.1f}%")

    # MODIFICATION: Print the letter grade distribution.
    print("Letter grade distribution:")
    for letter, amount in letter_counts.items():
        print(f"  {letter}: {amount}")

if __name__ == "__main__":
    analyze_grades()
