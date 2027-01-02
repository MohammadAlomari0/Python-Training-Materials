"""Mini Project: The Smart Student Grade Analyzer (Reference Solution).

Combines Module 01 (Foundations & Syntax) and Module 02 (Functional Programming
& Error Handling) into a modular, crash-proof grade analysis CLI.
"""

PASSING_SCORE = 60.0
total_students_processed = 0


def parse_raw_scores(raw_input_str):
    """Parse a comma-separated string of scores into a list of floats."""
    parsed_scores = []
    for raw_item in raw_input_str.split(","):
        cleaned = raw_item.strip()
        if not cleaned:
            continue

        try:
            score = float(cleaned)
        except ValueError:
            print(f"Warning: Skipping invalid entry '{cleaned}'.")
        else:
            parsed_scores.append(score)

    return parsed_scores


def clean_and_curve_scores(scores, curve_bonus=5.0):
    """Filter scores to [0.0, 100.0] and apply a capped bonus curve."""
    valid_scores = list(filter(lambda s: 0.0 <= s <= 100.0, scores))
    curved_scores = list(map(lambda s: min(s + curve_bonus, 100.0), valid_scores))  # noqa: C417
    return curved_scores


def calculate_statistics(scores):
    """Compute (average, highest, lowest) safely, handling empty score lists."""
    try:
        average = sum(scores) / len(scores)
    except ZeroDivisionError:
        print("Error: No valid scores available to calculate an average.")
        return 0.0, 0.0, 0.0

    highest = max(scores)
    lowest = min(scores)
    return average, highest, lowest


def determine_grade(average, passing_score=PASSING_SCORE):
    """Return (letter_grade, status) from an average score."""
    if average >= 90:
        letter_grade = "A"
    elif average >= 80:
        letter_grade = "B"
    elif average >= 70:
        letter_grade = "C"
    elif average >= 60:
        letter_grade = "D"
    else:
        letter_grade = "F"

    status = "PASSED" if average >= passing_score else "FAILED"
    return letter_grade, status


def record_student_report(student_name, average, letter_grade, status):
    """Increment the global student counter and print the report via a nested function."""
    global total_students_processed
    total_students_processed += 1

    report_header = f"--- Student Report #{total_students_processed}: {student_name.strip().title()} ---"

    def print_summary():
        print(report_header)
        print(f"Average Score: {average:.2f} | Grade: {letter_grade} | Status: {status}")

    print_summary()


def main():
    """Run the interactive student grade analyzer CLI loop."""
    while True:
        student_name = input("Enter student name (or 'quit' to exit): ")
        if student_name.strip().lower() == "quit":
            print(f"Session complete. Total students processed: {total_students_processed}")
            break

        raw_scores = input("Enter comma-separated scores: ")
        parsed_scores = parse_raw_scores(raw_scores)

        bonus_input = input("Enter bonus curve (press Enter for default 5.0): ").strip()
        try:
            if bonus_input == "":
                curved_scores = clean_and_curve_scores(parsed_scores)
            else:
                bonus = float(bonus_input)
                curved_scores = clean_and_curve_scores(parsed_scores, curve_bonus=bonus)
        except ValueError:
            print("Warning: Invalid bonus value. Using default bonus (5.0).")
            curved_scores = clean_and_curve_scores(parsed_scores)
        finally:
            print("Score processing step complete.")

        average, highest, lowest = calculate_statistics(curved_scores)
        if len(curved_scores) > 0:
            letter_grade, status = determine_grade(average)
            record_student_report(student_name, average, letter_grade, status)
            print(f"Highest: {highest:.2f} | Lowest: {lowest:.2f}")


if __name__ == "__main__":
    main()
