# objectoriented.py - Grade analysis written in an object-oriented style.
# Annotation key:
#   STRENGTH     = a readability strength
#   WEAKNESS     = a readability weakness
#   MODIFICATION = code added for the new requirement (letter grade distribution)

# STRENGTH: The class name states its purpose, and all grade-related behavior
# lives in one place.
# WEAKNESS: No docstrings on the class or its methods, so a reader must read
# each method body to confirm what it returns.
class GradeAnalyzer:
    def __init__(self, grades):
        # STRENGTH: The data is passed in rather than hard-coded, so the
        # class can analyze any list of grades.
        self.grades = grades

    # STRENGTH: Each method has one job and a get_ name that describes the
    # value it returns.
    def get_count(self):
        return len(self.grades)

    def get_average(self):
        # WEAKNESS: No guard for an empty list; this would raise a
        # ZeroDivisionError without a clear message.
        return sum(self.grades) / len(self.grades)

    def get_highest(self):
        return max(self.grades)

    def get_lowest(self):
        return min(self.grades)

    def get_pass_rate(self):
        # WEAKNESS: 70 is a magic number; a named class constant such as
        # PASSING_GRADE = 70 would make the rule self-documenting.
        # STRENGTH: The generator expression is compact and idiomatic.
        passing_count = sum(1 for grade in self.grades if grade >= 70)
        return (passing_count / len(self.grades)) * 100

    # MODIFICATION: Two new methods follow the existing pattern, so the
    # feature slots in without changing any other method.
    @staticmethod
    def get_letter(grade):
        if grade >= 90:
            return "A"
        if grade >= 80:
            return "B"
        if grade >= 70:
            return "C"
        if grade >= 60:
            return "D"
        return "F"

    def get_letter_distribution(self):
        distribution = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
        for grade in self.grades:
            distribution[self.get_letter(grade)] += 1
        return distribution

    # STRENGTH: The report method reads almost like the printed output.
    # WEAKNESS: Printing is built into the class, so displaying results in
    # another format (a file, a web page) means editing or subclassing it.
    def print_results(self):
        print("Grade Analysis Results:")
        print(f"Total students: {self.get_count()}")
        print(f"Average grade: {self.get_average():.1f}")
        print(f"Highest grade: {self.get_highest()}")
        print(f"Lowest grade: {self.get_lowest()}")
        print(f"Pass rate: {self.get_pass_rate():.1f}%")
        # MODIFICATION: Print the letter grade distribution.
        print("Letter grade distribution:")
        for letter, amount in self.get_letter_distribution().items():
            print(f"  {letter}: {amount}")

def analyze_grades():
    grades = [85, 92, 78, 96, 88, 73, 91, 87, 94, 82]
    analyzer = GradeAnalyzer(grades)
    analyzer.print_results()

if __name__ == "__main__":
    analyze_grades()
