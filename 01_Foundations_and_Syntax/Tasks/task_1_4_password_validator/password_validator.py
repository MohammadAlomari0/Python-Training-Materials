while True:
    password = input("Enter a password: ")
    has_upper = has_lower = has_digit = has_special = False

    for char in password:
        if char.isupper():
            has_upper = True
        elif char.islower():
            has_lower = True
        elif char.isdigit():
            has_digit = True
        elif char in "!@#$%^&":
            has_special = True

    rules = [
        (len(password) >= 8, "At least 8 characters"),
        (has_upper, "At least one uppercase letter"),
        (has_lower, "At least one lowercase letter"),
        (has_digit, "At least one digit"),
        (has_special, "At least one special character"),
    ]

    passed = 0
    for is_met, message in rules:
        if is_met:
            passed += 1
        else:
            print(f"Failed: {message}")

    print(f"Rules passed: {passed}/5")

    if passed == 5:
        print("Success !Password is valid and strong")
        break
    