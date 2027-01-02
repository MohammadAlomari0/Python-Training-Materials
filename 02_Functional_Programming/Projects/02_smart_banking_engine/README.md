# Mini Project 02: The Smart Banking & Transaction Engine

> **Challenge Level:** Intermediate / Hard (Modules 01 & 02)

## Scenario

After building the Grade Analyzer in Project 01, you have been promoted to build a more advanced, crash-proof **Smart Banking & Transaction Engine** for the terminal.

Your program must protect the account with a **PIN authentication loop (3 attempts max)**, generate dynamic fee calculators using **closures (function factories)**, process single deposits and withdrawals, run **batch deposit pipelines** using higher-order functions (`filter`, `map`, and `lambda`), safely recover from corrupted inputs and zero-length batches, maintain **multiple global state counters**, and print a formatted account statement via a nested function.

Everything is built **strictly with Module 01 & Module 02 concepts**—no dictionaries, sets, classes, or file I/O required!

### What Makes This Harder Than Project 01?

| Concept | Project 01 (Grade Analyzer) | Project 02 (Banking Engine) |
| ------- | --------------------------- | --------------------------- |
| **Authentication** | Single name prompt | 4-digit PIN validation loop with 3-attempt lockout |
| **Scope & Closures** | Single `global` counter + 1 nested printer | **Function factory closure** (`create_fee_calculator`) + **3 global variables** + nested statement renderer |
| **Higher-Order Functions** | Direct `filter`/`map` calls | Custom higher-order function accepting **two callbacks** (`validator_fn`, `transform_fn`) |
| **Return Unpacking** | 2–3 return values | **4-value tuple unpacking** + `(success, message)` result tuples |
| **CLI Flow** | Linear prompt loop | **5-option interactive menu** with isolated `try/except/else/finally` blocks |

---

## Project Files

* **Starter File (write your code here):** [`banking_engine.py`](./banking_engine.py)
* **Automated Test Script:** [`test_banking_engine.py`](./test_banking_engine.py)
* **Reference Solution:** [`banking_engine_solution.py`](./banking_engine_solution.py)

---

## Step-by-Step Requirements

Open [`banking_engine.py`](./banking_engine.py) and implement **Points 1–10** in order:

### Point 1 — Constants & Multi-Variable Global State
Keep these constants and starting globals at the top of the file:
```python
ACCOUNT_PIN = "4321"
MAX_PIN_ATTEMPTS = 3
MAX_BATCH_AMOUNT = 5000.0
WITHDRAWAL_FEE_RATE = 0.02
MIN_WITHDRAWAL_FEE = 1.50

account_balance = 1000.0
total_fees_collected = 0.0
transaction_count = 0
```

### Point 2 — `authenticate_user(correct_pin=ACCOUNT_PIN, max_attempts=MAX_PIN_ATTEMPTS)`
1. Track `attempts = 0` and loop with `while attempts < max_attempts:`.
2. Prompt `entered_pin = input("Enter 4-digit PIN: ").strip()`.
3. Validate format: if `len(entered_pin) != 4 or not entered_pin.isdigit()`:
   * Increment `attempts += 1`
   * Print `f"Invalid format: PIN must be exactly 4 digits. Attempts left: {max_attempts - attempts}"`
   * `continue` to the next attempt.
4. If `entered_pin == correct_pin`:
   * Print `"Authentication successful! Welcome to Smart Bank."`
   * Return `True`.
5. Otherwise:
   * Increment `attempts += 1`
   * Print `f"Incorrect PIN. Attempts left: {max_attempts - attempts}"`
6. After the loop ends (all attempts used), print `"Account locked: Too many failed PIN attempts."` and return `False`.

### Point 3 — `create_fee_calculator(rate, min_fee=1.0)` (Closure / Function Factory)
1. Define a nested function `calculate_fee(amount)` inside `create_fee_calculator`.
2. Inside `calculate_fee`, return `round(max(amount * rate, min_fee), 2)`.
   *(Notice how the inner function remembers `rate` and `min_fee` from the enclosing scope!)*
3. Return the function object `calculate_fee` (without parentheses).

### Point 4 — `parse_transaction_batch(raw_batch_str)` (`for` Loop + `try/except/else`)
1. Create an empty list `parsed_amounts = []`.
2. Split `raw_batch_str` by `";"` and iterate with a `for` loop.
3. Strip each item with `.strip()`. If empty, `continue`.
4. Use `try / except ValueError / else` to convert to `float`:
   * In `except ValueError`: print `f"Warning: Ignoring corrupted entry '{cleaned}'."`
   * In `else`: append the float to `parsed_amounts`.
5. Return `parsed_amounts`.

### Point 5 — `apply_transaction_pipeline(amounts, validator_fn, transform_fn)` (Higher-Order Function)
1. Use `filter(validator_fn, amounts)` and wrap in `list(...)` → `valid`.
2. Use `map(transform_fn, valid)` and wrap in `list(...)` → `processed`.
3. Return both lists: `valid, processed`.

### Point 6 — `calculate_batch_summary(valid_amounts, net_amounts)` (`ZeroDivisionError` + 4-Tuple Return)
1. Wrap `average_net = sum(net_amounts) / len(net_amounts)` in `try / except ZeroDivisionError`:
   * On `ZeroDivisionError`: print `"Error: No valid transactions found in batch."` and return `0, 0.0, 0.0, 0.0`.
2. Otherwise compute:
   * `count = len(net_amounts)`
   * `total_net = round(sum(net_amounts), 2)`
   * `total_fees = round(sum(valid_amounts) - sum(net_amounts), 2)`
   * `avg_net = round(average_net, 2)`
3. Return `count, total_net, total_fees, avg_net`.

### Point 7 — `process_withdrawal(amount, fee_fn)` (Global State + Callback Function)
1. Declare `global account_balance, total_fees_collected, transaction_count`.
2. If `amount <= 0`: return `(False, "Error: Withdrawal amount must be greater than 0.")`.
3. Compute `fee = fee_fn(amount)` and `total_deduction = round(amount + fee, 2)`.
4. If `total_deduction > account_balance`:
   return `(False, f"Insufficient funds: Need ${total_deduction:.2f} (includes ${fee:.2f} fee), available ${account_balance:.2f}.")`.
5. Update globals:
   * `account_balance = round(account_balance - total_deduction, 2)`
   * `total_fees_collected = round(total_fees_collected + fee, 2)`
   * `transaction_count += 1`
6. Return `(True, f"Withdrew ${amount:.2f} (Fee: ${fee:.2f}). New Balance: ${account_balance:.2f}")`.

### Point 8 — `process_deposit(amount)` (Global State)
1. Declare `global account_balance, transaction_count`.
2. If `amount <= 0`: return `(False, "Error: Deposit amount must be greater than 0.")`.
3. Update `account_balance = round(account_balance + amount, 2)` and `transaction_count += 1`.
4. Return `(True, f"Deposited ${amount:.2f}. New Balance: ${account_balance:.2f}")`.

### Point 9 — `print_account_statement(owner_name)` (Enclosing Scope Nested Function)
1. Define enclosing variable:
   `title = f"=== ACCOUNT STATEMENT: {owner_name.strip().upper()} ==="`
2. Define nested function `render_lines()` that prints:
   * `title`
   * `f"Current Balance: ${account_balance:.2f}"`
   * `f"Total Transactions: {transaction_count}"`
   * `f"Total Fees Collected: ${total_fees_collected:.2f}"`
3. Call `render_lines()`.

### Point 10 — `main()` Interactive 5-Option Banking Menu
1. Declare `global account_balance, total_fees_collected, transaction_count`.
2. Call `if not authenticate_user(): return`.
3. Prompt `owner_name = input("Enter account owner name: ")`.
4. Create two fee calculator closures:
   * `withdrawal_fee_fn = create_fee_calculator(WITHDRAWAL_FEE_RATE, min_fee=MIN_WITHDRAWAL_FEE)`
   * `batch_fee_fn = create_fee_calculator(0.01, min_fee=0.50)`
5. Loop with `while True:`, print the menu, and prompt `choice = input("Select an option (1-5): ").strip()`:
   * **`"1"` (Deposit):** Use `try / except ValueError / else / finally` around `float(input("Enter deposit amount: "))`, calling `process_deposit(amount)` in `else` and printing the returned message. Print `"Error: Please enter a valid number."` on `ValueError` and `"Operation finished."` in `finally`.
   * **`"2"` (Withdraw):** Same `try / except ValueError / else / finally` pattern calling `process_withdrawal(amount, withdrawal_fee_fn)`.
   * **`"3"` (Batch Deposit):** Prompt `raw_batch = input("Enter semicolon-separated deposit amounts: ")`, call `parsed = parse_transaction_batch(raw_batch)`, pass two `lambda` expressions into `apply_transaction_pipeline`:
     * Validator: `lambda a: 0 < a <= MAX_BATCH_AMOUNT`
     * Transform: `lambda a: round(a - batch_fee_fn(a), 2)`
     Call `count, total_net, total_fees, avg_net = calculate_batch_summary(valid_amounts, net_amounts)`. If `count > 0`, add `total_net` to `account_balance`, `total_fees` to `total_fees_collected`, `count` to `transaction_count`, and print:
     `f"Batch Summary -> Count: {count} | Net Added: ${total_net:.2f} | Fees: ${total_fees:.2f} | Avg Net: ${avg_net:.2f}"`
   * **`"4"` (Statement):** Call `print_account_statement(owner_name)`.
   * **`"5"` (Exit):** Print `"Thank you for using Smart Bank. Goodbye!"` and `break`.
   * **Any other choice:** Print `"Invalid menu choice. Please select 1-5."`.
6. Call `main()` inside `if __name__ == "__main__":`.

---

## How to Test Your Code

Run the automated test script inside this folder to verify AST requirements, unit tests, a full multi-step banking session, and the 3-attempt PIN lockout:

```bash
cd Projects/02_smart_banking_engine
python3 test_banking_engine.py
```
