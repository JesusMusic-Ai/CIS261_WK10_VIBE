#James R. Laudermilk
#CIS261
#WK10 VIBE Coding
# VIBE generated the calculator from the lab prompt using a list of dictionaries.

import math
import os
import sys


DATA_FILE = "student_grades.txt"


def calculate_grade(average):
    """Return the letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def load_students(filename=DATA_FILE):
    """Load student records, skipping malformed rows with a clear warning."""
    students = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, row in enumerate(file, start=1):
                fields = row.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Warning: Skipping malformed row {line_number} in {filename}.")
                    continue
                try:
                    student = {
                        "name": fields[0],
                        "id": fields[1],
                        "test1": float(fields[2]),
                        "test2": float(fields[3]),
                        "test3": float(fields[4]),
                        "average": float(fields[5]),
                        "grade": fields[6],
                    }
                    numeric_values = (
                        student["test1"],
                        student["test2"],
                        student["test3"],
                        student["average"],
                    )
                    if not all(math.isfinite(value) for value in numeric_values):
                        raise ValueError("non-finite score")
                except ValueError:
                    print(f"Warning: Skipping invalid data on row {line_number} in {filename}.")
                    continue
                students.append(student)
    except FileNotFoundError:
        print(f"No saved student records found. Starting with an empty list.")
    except OSError as error:
        print(f"Error loading {filename}: {error}")
    return students


def save_students(students, filename=DATA_FILE):
    """Save all student records using the required pipe-delimited format."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f'{student["name"]}|{student["id"]}|'
                    f'{student["test1"]:.2f}|{student["test2"]:.2f}|'
                    f'{student["test3"]:.2f}|{student["average"]:.2f}|'
                    f'{student["grade"]}\n'
                )
    except OSError as error:
        print(f"Error saving {filename}: {error}")
        return False
    print(f"Student records saved to {filename}.")
    return True


def prompt_text(prompt):
    """Read a non-empty string that will remain safe in a delimited file."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank. Please try again.")
        elif "|" in value:
            print("The pipe character (|) is not allowed. Please try again.")
        else:
            return value


def prompt_score(prompt):
    """Read a finite test score from 0 through 100."""
    while True:
        try:
            score = float(input(prompt))
        except ValueError:
            print("Enter a valid number from 0 to 100.")
            continue
        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Enter a valid number from 0 to 100.")
            continue
        return score


def add_student(students):
    """Prompt for a student and add the calculated record."""
    name = prompt_text("Enter student name: ")
    student_id = prompt_text("Enter student ID: ")
    test1 = prompt_score("Enter test 1 score: ")
    test2 = prompt_score("Enter test 2 score: ")
    test3 = prompt_score("Enter test 3 score: ")
    average = (test1 + test2 + test3) / 3
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Student {name} added with an average of {average:.2f} ({calculate_grade(average)}).")


def display_students(students):
    """Display all student records in an aligned table."""
    if not students:
        print("There are no student records to display.")
        return

    headers = ("Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student["name"],
            student["id"],
            f'{student["test1"]:.2f}',
            f'{student["test2"]:.2f}',
            f'{student["test3"]:.2f}',
            f'{student["average"]:.2f}',
            student["grade"],
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    print(separator)
    print("| " + " | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)) + " |")
    print(separator)
    for row in rows:
        print("| " + " | ".join(value.ljust(widths[index]) for index, value in enumerate(row)) + " |")
    print(separator)


def search_student(students):
    """Display records whose names exactly match, ignoring letter case."""
    name = input("Enter the student name to search for: ").strip()
    matches = [
        student for student in students
        if student["name"].casefold() == name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student named {name!r} was found.")


def show_statistics(students):
    """Display highest, lowest, and class average scores."""
    if not students:
        print("Statistics are unavailable because there are no student records.")
        return

    highest = max(student["average"] for student in students)
    lowest = min(student["average"] for student in students)
    class_average = sum(student["average"] for student in students) / len(students)
    highest_names = ", ".join(
        student["name"] for student in students if student["average"] == highest
    )
    lowest_names = ", ".join(
        student["name"] for student in students if student["average"] == lowest
    )
    print(f"Highest average: {highest:.2f} ({highest_names})")
    print(f"Lowest average:  {lowest:.2f} ({lowest_names})")
    print(f"Class average:   {class_average:.2f}")


def get_menu_choice():
    """Read a menu line, returning ESC immediately when a TTY sends that key."""
    if os.name != "posix" or not sys.stdin.isatty():
        return input("Select an option (or press ESC to save and exit): ").strip()

    import termios
    import tty

    print("Select an option (or press ESC to save and exit): ", end="", flush=True)
    descriptor = sys.stdin.fileno()
    original_settings = termios.tcgetattr(descriptor)
    characters = []
    try:
        tty.setcbreak(descriptor)
        while True:
            character = sys.stdin.read(1)
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).strip()
            if character in ("\x7f", "\b"):
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
                continue
            if character == "\x03":
                raise KeyboardInterrupt
            characters.append(character)
            print(character, end="", flush=True)
    finally:
        termios.tcsetattr(descriptor, termios.TCSADRAIN, original_settings)


def main():
    """Run the student grade calculator menu."""
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")

    while True:
        print("\nStudent Grade Calculator")
        print("1. Add student")
        print("2. Display all students")
        print("3. Search for a student by name")
        print("4. Show class statistics")
        print("5. Save and exit")
        try:
            choice = get_menu_choice()
        except EOFError:
            print("\nInput closed. Saving and exiting.")
            if save_students(students):
                return
            continue
        except KeyboardInterrupt:
            print("\nInterrupted. Returning to the menu.")
            continue

        if choice in ("5", "\x1b"):
            if save_students(students):
                print("Goodbye.")
                return
        elif choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            show_statistics(students)
        else:
            print("Invalid option. Please choose 1, 2, 3, 4, or 5.")


if __name__ == "__main__":
    main()
