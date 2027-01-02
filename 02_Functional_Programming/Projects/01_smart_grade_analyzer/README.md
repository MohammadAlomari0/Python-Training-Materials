# Mini Project: The Smart Student Grade Analyzer

## Scenario

You have been hired by a coding academy to build a modular, crash-proof **Student Grade Analyzer**. Instructors type a student's name and a comma-separated list of raw exam scores—which often contain typos (like `"abc"`), extra spaces, or out-of-range numbers (like `-10` or `120`).

Your program must clean and validate the scores, apply an optional bonus curve, calculate key statistics, assign a letter grade, track how many students have been processed across the session, and keep running until the instructor types `"quit"`.

This project combines **Module 01 (Foundations & Syntax)** and **Module 02 (Functional Programming & Error Handling)** into one cohesive application:

| Module | Concepts Practiced |
| ------ | ------------------ |
| **Module 01** | PEP 8 naming & constants, docstrings, data types & casting, string methods (`.strip()`, `.split()`, `.title()`, `.lower()`), arithmetic/comparison/logical operators, `input()`/`print()` + f-strings (`:.2f`), `if`/`elif`/`else`, `for` & `while` loops, `break` & `continue` |
| **Module 02** | Defining modular functions (`def`), positional & keyword arguments, default parameters, returning multiple values (tuple unpacking), LEGB scope (`global` + enclosing nested function), `lambda` with `filter()` & `map()`, and full exception handling (`try`/`except`/`else`/`finally`) |

---

## Project Files

* **Starter File (write your code here):** [`grade_analyzer.py`](./grade_analyzer.py)
* **Automated Test Script:** [`test_grade_analyzer.py`](./test_grade_analyzer.py)
* **Reference Solution:** [`grade_analyzer_solution.py`](./grade_analyzer_solution.py)

---

## Step-by-Step Requirements

Open [`grade_analyzer.py`](./grade_analyzer.py) and implement each point in order:

### Point 1 — Global Constants & Session State
1. Keep the module docstring at the top of the file.
2. Define a constant `PASSING_SCORE = 60.0`.
3. Define a global counter `total_students_processed = 0`.

### Point 2 — `parse_raw_scores(raw_input_str)` (`for` Loop + `try/except/else`)
1. Create an empty list `parsed_scores = []`.
2. Split `raw_input_str` by `","` and iterate over each piece with a `for` loop.
3. Strip whitespace with `.strip()`. If the stripped string is empty, `continue` to the next item.
4. Use a `try / except ValueError / else` block to convert each item to `float`:
   * In `except ValueError`: print `f"Warning: Skipping invalid entry '{cleaned}'."`
   * In `else`: append the float to `parsed_scores`.
5. Return `parsed_scores`.

### Point 3 — `clean_and_curve_scores(scores, curve_bonus=5.0)` (Default Parameter + `filter` & `map` with `lambda`)
1. Use `filter()` with a `lambda` expression to keep only scores between `0.0` and `100.0` inclusive (`0.0 <= s <= 100.0`).
2. Use `map()` with a `lambda` expression to add `curve_bonus` to each valid score, capped at `100.0` (`min(s + curve_bonus, 100.0)`).
3. Return the resulting list `curved_scores`.

### Point 4 — `calculate_statistics(scores)` (`ZeroDivisionError` + Multiple Return Values)
1. Wrap the average calculation (`sum(scores) / len(scores)`) in a `try / except ZeroDivisionError` block:
   * If `ZeroDivisionError` occurs (empty list), print `"Error: No valid scores available to calculate an average."` and return `0.0, 0.0, 0.0`.
2. Otherwise, compute `highest = max(scores)` and `lowest = min(scores)`, and return all three values: `average, highest, lowest`.

### Point 5 — `determine_grade(average, passing_score=PASSING_SCORE)` (`if`/`elif`/`else`)
1. Assign a letter grade using `if / elif / else`:
   * `>= 90` → `"A"`
   * `>= 80` → `"B"`
   * `>= 70` → `"C"`
   * `>= 60` → `"D"`
   * `< 60` → `"F"`
2. Set `status = "PASSED"` if `average >= passing_score` else `"FAILED"`.
3. Return both values: `letter_grade, status`.

### Point 6 — `record_student_report(student_name, average, letter_grade, status)` (`global` + Enclosing Scope)
1. Declare `global total_students_processed` and increment it by `1` (`total_students_processed += 1`).
2. Create an enclosing-scope variable:
   `report_header = f"--- Student Report #{total_students_processed}: {student_name.strip().title()} ---"`
3. Define a nested inner function `print_summary()` that prints:
   * `report_header` (from the enclosing scope)
   * `f"Average Score: {average:.2f} | Grade: {letter_grade} | Status: {status}"`
4. Call `print_summary()`.

### Point 7 — `main()` Interactive Session Loop (`while`, `break`, Keyword Argument, `finally`)
1. Run an infinite `while True:` loop:
   * Prompt: `student_name = input("Enter student name (or 'quit' to exit): ")`
   * If `student_name.strip().lower() == "quit"`:
     print `f"Session complete. Total students processed: {total_students_processed}"` and `break`.
   * Prompt: `raw_scores = input("Enter comma-separated scores: ")`
   * Call `parsed_scores = parse_raw_scores(raw_scores)`.
   * Prompt: `bonus_input = input("Enter bonus curve (press Enter for default 5.0): ").strip()`
   * Inside a `try / except ValueError / finally` block:
     * If `bonus_input == ""`: call `curved_scores = clean_and_curve_scores(parsed_scores)` (default parameter).
     * Else: convert `bonus = float(bonus_input)` and call `curved_scores = clean_and_curve_scores(parsed_scores, curve_bonus=bonus)` (keyword argument).
     * On `ValueError`: print `"Warning: Invalid bonus value. Using default bonus (5.0)."` and call `curved_scores = clean_and_curve_scores(parsed_scores)`.
     * In `finally`: print `"Score processing step complete."`
   * Unpack `average, highest, lowest = calculate_statistics(curved_scores)`.
   * If `len(curved_scores) > 0`:
     * Unpack `letter_grade, status = determine_grade(average)`.
     * Call `record_student_report(student_name, average, letter_grade, status)`.
     * Print `f"Highest: {highest:.2f} | Lowest: {lowest:.2f}"`.
2. Call `main()` inside `if __name__ == "__main__":`.

---

## How to Test Your Code

Run the automated test script inside this folder to verify both your individual functions and a full interactive terminal session:

```bash
cd Projects/01_smart_grade_analyzer
python3 test_grade_analyzer.py
```
