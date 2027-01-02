"""Automated test runner for Module 02 Mini Project: The Smart Student Grade Analyzer."""

import ast
import importlib.util
import subprocess
import sys
from pathlib import Path


def load_module(target_path):
    """Dynamically load the student's Python module for unit testing."""
    spec = importlib.util.spec_from_file_location("grade_analyzer_target", target_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_ast_requirements(tree):
    """Verify Module 02 language features are present in the AST."""
    if not ast.get_docstring(tree):
        raise AssertionError("Module docstring missing at the top of the file.")

    has_lambda = any(isinstance(node, ast.Lambda) for node in ast.walk(tree))
    called_names = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    has_global = any(isinstance(node, ast.Global) for node in ast.walk(tree))
    has_try_finally = any(isinstance(node, ast.Try) and bool(node.finalbody) for node in ast.walk(tree))
    has_nested_func = any(
        isinstance(node, ast.FunctionDef)
        and any(isinstance(child, ast.FunctionDef) for child in node.body)
        for node in ast.walk(tree)
    )

    missing = []
    if not has_lambda:
        missing.append("lambda expression")
    if "filter" not in called_names:
        missing.append("filter()")
    if "map" not in called_names:
        missing.append("map()")
    if not has_global:
        missing.append("global keyword")
    if not has_nested_func:
        missing.append("nested function (enclosing scope)")
    if not has_try_finally:
        missing.append("try...finally block")

    if missing:
        raise AssertionError(
            "Missing required Module 02 concepts: "
            f"{', '.join(missing)}. Check the README step-by-step points."
        )


def run_unit_tests(mod):
    """Unit-test each individual function required by the specification."""
    parsed = mod.parse_raw_scores("85, -10, abc, 98, , 120, 72")
    assert parsed == [85.0, -10.0, 98.0, 120.0, 72.0], f"parse_raw_scores returned {parsed}"

    curved_default = mod.clean_and_curve_scores(parsed)
    assert curved_default == [90.0, 100.0, 77.0], f"clean_and_curve_scores (default) returned {curved_default}"

    curved_custom = mod.clean_and_curve_scores([40.0, 50.0], curve_bonus=2.5)
    assert curved_custom == [42.5, 52.5], f"clean_and_curve_scores (custom) returned {curved_custom}"

    avg, high, low = mod.calculate_statistics([90.0, 100.0, 77.0])
    assert round(avg, 2) == 89.0 and high == 100.0 and low == 77.0, (
        f"calculate_statistics returned {(avg, high, low)}"
    )

    empty_stats = mod.calculate_statistics([])
    assert empty_stats == (0.0, 0.0, 0.0), f"calculate_statistics([]) returned {empty_stats}"

    assert mod.determine_grade(92.0) == ("A", "PASSED"), "Grade A test failed."
    assert mod.determine_grade(89.0) == ("B", "PASSED"), "Grade B test failed."
    assert mod.determine_grade(75.0) == ("C", "PASSED"), "Grade C test failed."
    assert mod.determine_grade(60.0) == ("D", "PASSED"), "Grade D test failed."
    assert mod.determine_grade(47.5) == ("F", "FAILED"), "Grade F test failed."


def run_cli_test(target_path):
    """Run an end-to-end interactive CLI test with simulated terminal input."""
    simulated_inputs = [
        "  alice smith  ",
        "85, -10, abc, 98, 120, 72",
        "",
        "bob",
        "40, 50",
        "2.5",
        "charlie",
        "xyz, -5, 200",
        "not_a_number",
        "quit",
    ]
    input_string = "\n".join(simulated_inputs) + "\n"

    process = subprocess.run(
        [sys.executable, str(target_path)],
        input=input_string,
        text=True,
        capture_output=True,
        check=False,
    )

    if process.returncode != 0:
        raise AssertionError(f"Script crashed during CLI run:\n{process.stderr}")

    output = process.stdout
    expected_snippets = [
        "Warning: Skipping invalid entry 'abc'.",
        "Score processing step complete.",
        "--- Student Report #1: Alice Smith ---",
        "Average Score: 89.00 | Grade: B | Status: PASSED",
        "Highest: 100.00 | Lowest: 77.00",
        "--- Student Report #2: Bob ---",
        "Average Score: 47.50 | Grade: F | Status: FAILED",
        "Highest: 52.50 | Lowest: 42.50",
        "Warning: Invalid bonus value. Using default bonus (5.0).",
        "Error: No valid scores available to calculate an average.",
        "Session complete. Total students processed: 2",
    ]

    for snippet in expected_snippets:
        if snippet not in output:
            raise AssertionError(
                f"Expected output snippet not found:\n   Expected: {snippet}\n\n--- Raw Output ---\n{output}"
            )


def run_test():
    """Execute AST checks, unit tests, and end-to-end CLI tests."""
    target_file = sys.argv[1] if len(sys.argv) > 1 else "grade_analyzer.py"
    target_path = Path(__file__).parent / target_file

    print(f"Running automated test for {target_file}...\n")

    if not target_path.exists():
        print(f"❌ Error: Could not find '{target_file}'. Make sure you are in the correct directory.")
        sys.exit(1)

    try:
        source_code = target_path.read_text(encoding="utf-8")
        tree = ast.parse(source_code)
    except SyntaxError as e:
        print(f"❌ Syntax Error Detected:\n   Line {e.lineno}: {e.msg}")
        sys.exit(1)

    try:
        check_ast_requirements(tree)
        print("✅ AST check passed (lambda, filter, map, global, nested function, try/finally).")

        mod = load_module(target_path)
        run_unit_tests(mod)
        print("✅ Function unit tests passed.")

        run_cli_test(target_path)
        print("✅ End-to-end interactive CLI test passed.")
        print("\n🏆 All tests passed! Your Smart Student Grade Analyzer is rock solid.")
    except AssertionError as e:
        print(f"❌ Test Failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_test()
