"""Automated test runner for Mini Project 02: The Smart Banking & Transaction Engine."""

import ast
import importlib.util
import subprocess
import sys
from pathlib import Path


def load_module(target_path):
    """Dynamically load the student's Python module for unit testing."""
    spec = importlib.util.spec_from_file_location("banking_engine_target", target_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_ast_requirements(tree):
    """Verify required Module 02 concepts are implemented in the AST."""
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
    nested_func_count = sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        and any(isinstance(child, ast.FunctionDef) for child in node.body)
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
    if nested_func_count < 2:
        missing.append("at least 2 nested functions (closure factory + statement renderer)")
    if not has_try_finally:
        missing.append("try...finally block")

    if missing:
        raise AssertionError(
            "Missing required Module 02 concepts: "
            f"{', '.join(missing)}. Check the README step-by-step points."
        )


def run_unit_tests(mod):
    """Unit-test each helper and stateful transaction function."""
    fee_fn = mod.create_fee_calculator(0.02, min_fee=1.50)
    assert callable(fee_fn), "create_fee_calculator must return a function."
    assert fee_fn(50.0) == 1.5, f"Expected fee 1.5 for 50.0, got {fee_fn(50.0)}"
    assert fee_fn(200.0) == 4.0, f"Expected fee 4.0 for 200.0, got {fee_fn(200.0)}"

    parsed = mod.parse_transaction_batch("100; -20; bad; ; 6000; 20")
    assert parsed == [100.0, -20.0, 6000.0, 20.0], f"parse_transaction_batch returned {parsed}"

    batch_fee = mod.create_fee_calculator(0.01, min_fee=0.50)
    valid, net = mod.apply_transaction_pipeline(
        parsed,
        lambda a: 0 < a <= 5000.0,
        lambda a: round(a - batch_fee(a), 2),
    )
    assert valid == [100.0, 20.0], f"Expected valid [100.0, 20.0], got {valid}"
    assert net == [99.0, 19.5], f"Expected net [99.0, 19.5], got {net}"

    summary = mod.calculate_batch_summary(valid, net)
    assert summary == (2, 118.5, 1.5, 59.25), f"calculate_batch_summary returned {summary}"

    empty_summary = mod.calculate_batch_summary([], [])
    assert empty_summary == (0, 0.0, 0.0, 0.0), f"calculate_batch_summary([], []) returned {empty_summary}"

    mod.account_balance = 1000.0
    mod.total_fees_collected = 0.0
    mod.transaction_count = 0

    ok_bad_dep, _ = mod.process_deposit(-10.0)
    assert not ok_bad_dep and mod.account_balance == 1000.0, "Negative deposit must be rejected."

    ok_dep, _ = mod.process_deposit(250.50)
    assert ok_dep and mod.account_balance == 1250.50 and mod.transaction_count == 1, "Deposit state update failed."

    ok_bad_w, _ = mod.process_withdrawal(0.0, fee_fn)
    assert not ok_bad_w and mod.account_balance == 1250.50, "Zero withdrawal must be rejected."

    ok_overdraft, _ = mod.process_withdrawal(5000.0, fee_fn)
    assert not ok_overdraft and mod.account_balance == 1250.50, "Overdraft withdrawal must be rejected."

    ok_w, _ = mod.process_withdrawal(200.0, fee_fn)
    assert ok_w and mod.account_balance == 1046.50, f"Unexpected balance after withdrawal: {mod.account_balance}"
    assert mod.total_fees_collected == 4.0 and mod.transaction_count == 2, "Fee/count state update failed."


def run_cli_tests(target_path):
    """Run full-session and PIN-lockout end-to-end CLI tests."""
    # Run 1: Full interactive session
    session_inputs = [
        "12ab",
        "9999",
        "4321",
        "  sara ali  ",
        "1",
        "abc",
        "1",
        "250.50",
        "2",
        "200",
        "2",
        "5000",
        "3",
        "100; -20; bad; 6000; 20",
        "3",
        "-5; oops",
        "4",
        "5",
    ]
    process = subprocess.run(
        [sys.executable, str(target_path)],
        input="\n".join(session_inputs) + "\n",
        text=True,
        capture_output=True,
        check=False,
    )
    if process.returncode != 0:
        raise AssertionError(f"Script crashed during full session CLI run:\n{process.stderr}")

    output = process.stdout
    expected_snippets = [
        "Invalid format: PIN must be exactly 4 digits. Attempts left: 2",
        "Incorrect PIN. Attempts left: 1",
        "Authentication successful! Welcome to Smart Bank.",
        "Error: Please enter a valid number.",
        "Operation finished.",
        "Deposited $250.50. New Balance: $1250.50",
        "Withdrew $200.00 (Fee: $4.00). New Balance: $1046.50",
        "Insufficient funds: Need $5100.00 (includes $100.00 fee), available $1046.50.",
        "Warning: Ignoring corrupted entry 'bad'.",
        "Batch Summary -> Count: 2 | Net Added: $118.50 | Fees: $1.50 | Avg Net: $59.25",
        "Error: No valid transactions found in batch.",
        "=== ACCOUNT STATEMENT: SARA ALI ===",
        "Current Balance: $1165.00",
        "Total Transactions: 4",
        "Total Fees Collected: $5.50",
        "Thank you for using Smart Bank. Goodbye!",
    ]
    for snippet in expected_snippets:
        if snippet not in output:
            raise AssertionError(
                f"Expected snippet missing from session output:\n   Expected: {snippet}\n\n--- Raw Output ---\n{output}"
            )

    # Run 2: Lockout test after 3 wrong PINs
    lockout_process = subprocess.run(
        [sys.executable, str(target_path)],
        input="0000\n1111\n2222\n",
        text=True,
        capture_output=True,
        check=False,
    )
    if lockout_process.returncode != 0:
        raise AssertionError(f"Script crashed during PIN lockout test:\n{lockout_process.stderr}")
    if "Account locked: Too many failed PIN attempts." not in lockout_process.stdout:
        raise AssertionError(
            "Lockout message missing after 3 failed PIN attempts.\n\n"
            f"--- Raw Output ---\n{lockout_process.stdout}"
        )


def run_test():
    """Execute AST checks, unit tests, and end-to-end CLI tests."""
    target_file = sys.argv[1] if len(sys.argv) > 1 else "banking_engine.py"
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
        print("✅ AST check passed (lambda, filter, map, global, 2+ nested functions, try/finally).")

        mod = load_module(target_path)
        run_unit_tests(mod)
        print("✅ Function unit tests passed.")

        run_cli_tests(target_path)
        print("✅ End-to-end full-session & PIN-lockout CLI tests passed.")
        print("\n🏆 All tests passed! Your Smart Banking & Transaction Engine is rock solid.")
    except AssertionError as e:
        print(f"❌ Test Failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_test()
