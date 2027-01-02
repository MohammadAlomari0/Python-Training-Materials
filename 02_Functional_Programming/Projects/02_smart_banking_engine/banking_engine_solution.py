"""Mini Project 02: The Smart Banking & Transaction Engine (Reference Solution).

Challenge project combining Module 01 (Foundations & Syntax) and Module 02
(Functional Programming, Closures, Higher-Order Pipelines & Error Handling).
"""

ACCOUNT_PIN = "4321"
MAX_PIN_ATTEMPTS = 3
MAX_BATCH_AMOUNT = 5000.0
WITHDRAWAL_FEE_RATE = 0.02
MIN_WITHDRAWAL_FEE = 1.50

account_balance = 1000.0
total_fees_collected = 0.0
transaction_count = 0


def authenticate_user(correct_pin=ACCOUNT_PIN, max_attempts=MAX_PIN_ATTEMPTS):
    """Prompt for a 4-digit PIN with up to `max_attempts` tries."""
    attempts = 0
    while attempts < max_attempts:
        entered_pin = input("Enter 4-digit PIN: ").strip()
        if len(entered_pin) != 4 or not entered_pin.isdigit():
            attempts += 1
            print(f"Invalid format: PIN must be exactly 4 digits. Attempts left: {max_attempts - attempts}")
            continue

        if entered_pin == correct_pin:
            print("Authentication successful! Welcome to Smart Bank.")
            return True

        attempts += 1
        print(f"Incorrect PIN. Attempts left: {max_attempts - attempts}")

    print("Account locked: Too many failed PIN attempts.")
    return False


def create_fee_calculator(rate, min_fee=1.0):
    """Return a closure that calculates round(max(amount * rate, min_fee), 2)."""

    def calculate_fee(amount):
        return round(max(amount * rate, min_fee), 2)

    return calculate_fee


def parse_transaction_batch(raw_batch_str):
    """Parse semicolon-separated amounts into a list of floats."""
    parsed_amounts = []
    for raw_item in raw_batch_str.split(";"):
        cleaned = raw_item.strip()
        if not cleaned:
            continue

        try:
            amount = float(cleaned)
        except ValueError:
            print(f"Warning: Ignoring corrupted entry '{cleaned}'.")
        else:
            parsed_amounts.append(amount)

    return parsed_amounts


def apply_transaction_pipeline(amounts, validator_fn, transform_fn):
    """Filter `amounts` with `validator_fn` and transform them with `transform_fn`."""
    valid = list(filter(validator_fn, amounts))
    processed = list(map(transform_fn, valid))
    return valid, processed


def calculate_batch_summary(valid_amounts, net_amounts):
    """Return (count, total_net, total_fees, avg_net) safely handling empty lists."""
    try:
        average_net = sum(net_amounts) / len(net_amounts)
    except ZeroDivisionError:
        print("Error: No valid transactions found in batch.")
        return 0, 0.0, 0.0, 0.0

    count = len(net_amounts)
    total_net = round(sum(net_amounts), 2)
    total_fees = round(sum(valid_amounts) - sum(net_amounts), 2)
    avg_net = round(average_net, 2)
    return count, total_net, total_fees, avg_net


def process_withdrawal(amount, fee_fn):
    """Validate and execute a withdrawal with a dynamic fee callback."""
    global account_balance, total_fees_collected, transaction_count

    if amount <= 0:
        return False, "Error: Withdrawal amount must be greater than 0."

    fee = fee_fn(amount)
    total_deduction = round(amount + fee, 2)
    if total_deduction > account_balance:
        return (
            False,
            (
                f"Insufficient funds: Need ${total_deduction:.2f} (includes ${fee:.2f} fee), "
                f"available ${account_balance:.2f}."
            ),
        )

    account_balance = round(account_balance - total_deduction, 2)
    total_fees_collected = round(total_fees_collected + fee, 2)
    transaction_count += 1
    return True, f"Withdrew ${amount:.2f} (Fee: ${fee:.2f}). New Balance: ${account_balance:.2f}"


def process_deposit(amount):
    """Validate and execute a single deposit."""
    global account_balance, transaction_count

    if amount <= 0:
        return False, "Error: Deposit amount must be greater than 0."

    account_balance = round(account_balance + amount, 2)
    transaction_count += 1
    return True, f"Deposited ${amount:.2f}. New Balance: ${account_balance:.2f}"


def print_account_statement(owner_name):
    """Print the formatted account statement using an enclosing-scope nested function."""
    title = f"=== ACCOUNT STATEMENT: {owner_name.strip().upper()} ==="

    def render_lines():
        print(title)
        print(f"Current Balance: ${account_balance:.2f}")
        print(f"Total Transactions: {transaction_count}")
        print(f"Total Fees Collected: ${total_fees_collected:.2f}")

    render_lines()


def main():
    """Run the interactive Smart Banking & Transaction Engine CLI loop."""
    global account_balance, total_fees_collected, transaction_count

    if not authenticate_user():
        return

    owner_name = input("Enter account owner name: ")
    withdrawal_fee_fn = create_fee_calculator(WITHDRAWAL_FEE_RATE, min_fee=MIN_WITHDRAWAL_FEE)
    batch_fee_fn = create_fee_calculator(0.01, min_fee=0.50)

    while True:
        print("\n1. Deposit | 2. Withdraw | 3. Batch Deposit | 4. Statement | 5. Exit")
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            try:
                amount = float(input("Enter deposit amount: "))
            except ValueError:
                print("Error: Please enter a valid number.")
            else:
                _, message = process_deposit(amount)
                print(message)
            finally:
                print("Operation finished.")
        elif choice == "2":
            try:
                amount = float(input("Enter withdrawal amount: "))
            except ValueError:
                print("Error: Please enter a valid number.")
            else:
                _, message = process_withdrawal(amount, withdrawal_fee_fn)
                print(message)
            finally:
                print("Operation finished.")
        elif choice == "3":
            raw_batch = input("Enter semicolon-separated deposit amounts: ")
            parsed = parse_transaction_batch(raw_batch)
            valid_amounts, net_amounts = apply_transaction_pipeline(
                parsed,
                lambda a: 0 < a <= MAX_BATCH_AMOUNT,
                lambda a: round(a - batch_fee_fn(a), 2),
            )
            count, total_net, total_fees, avg_net = calculate_batch_summary(valid_amounts, net_amounts)
            if count > 0:
                account_balance = round(account_balance + total_net, 2)
                total_fees_collected = round(total_fees_collected + total_fees, 2)
                transaction_count += count
                print(
                    f"Batch Summary -> Count: {count} | Net Added: ${total_net:.2f} | "
                    f"Fees: ${total_fees:.2f} | Avg Net: ${avg_net:.2f}"
                )
        elif choice == "4":
            print_account_statement(owner_name)
        elif choice == "5":
            print("Thank you for using Smart Bank. Goodbye!")
            break
        else:
            print("Invalid menu choice. Please select 1-5.")


if __name__ == "__main__":
    main()
