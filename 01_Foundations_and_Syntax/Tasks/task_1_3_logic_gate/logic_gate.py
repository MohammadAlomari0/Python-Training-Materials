print("--- Logic Gate Simulator ---")
gate = input("Select a gate (AND, OR, NOT, XOR): ").strip().upper()

if gate in ("AND", "OR", "NOT", "XOR"):
    text_a = input("Enter A (1/0 or True/False): ").strip().lower()
    text_b = "0"
    if gate != "NOT":
        text_b = input("Enter B (1/0 or True/False): ").strip().lower()

    valid = ("1", "0", "true", "false")
    if text_a in valid and text_b in valid:
        a = text_a in ("1", "true")
        b = text_b in ("1", "true")

        if gate == "AND":
            result = a and b
        elif gate == "OR":
            result = a or b
        elif gate == "NOT":
            result = not a
        else:
            result = (a or b) and not (a and b)

        print(f"Result: {result}")
    else:
        print("Invalid input")
else:
    print("Invalid gate")
    