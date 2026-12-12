
from datetime import date
from pathlib import Path
import random

PROJECTS = {
    "calculator": '''def calculate(a, operator, b):
    if operator == "+":
        return a + b
    if operator == "-":
        return a - b
    if operator == "*":
        return a * b
    if operator == "/":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    raise ValueError("Unknown operator")

if __name__ == "__main__":
    print("Calculator")
    a = float(input("First number: "))
    op = input("Operator (+, -, *, /): ")
    b = float(input("Second number: "))
    print("Result:", calculate(a, op, b))
''',

    "temperature_converter": '''def celsius_to_fahrenheit(c):
    return (c * 9 / 5) + 32

def fahrenheit_to_celsius(f):
    return (f - 32) * 5 / 9

if __name__ == "__main__":
    value = float(input("Temperature: "))
    unit = input("Convert from C or F? ").upper()
    if unit == "C":
        print(celsius_to_fahrenheit(value), "F")
    elif unit == "F":
        print(fahrenheit_to_celsius(value), "C")
    else:
        print("Invalid unit")
''',

    "word_counter": '''from collections import Counter

def analyze(text):
    words = text.lower().split()
    return {
        "words": len(words),
        "characters": len(text),
        "most_common": Counter(words).most_common(5)
    }

if __name__ == "__main__":
    text = input("Enter text: ")
    for key, value in analyze(text).items():
        print(f"{key}: {value}")
''',

    "number_game": '''import random

def play():
    secret = random.randint(1, 100)
    attempts = 0
    print("Guess a number between 1 and 100!")
    while True:
        guess = int(input("Your guess: "))
        attempts += 1
        if guess < secret:
            print("Too low!")
        elif guess > secret:
            print("Too high!")
        else:
            print(f"Correct! Attempts: {attempts}")
            break

if __name__ == "__main__":
    play()
''',

    "todo_manager": '''tasks = []

def add_task(task):
    tasks.append({"task": task, "done": False})

def complete_task(index):
    tasks[index]["done"] = True

def show_tasks():
    for i, task in enumerate(tasks):
        status = "Done" if task["done"] else "Pending"
        print(f"{i + 1}. {task['task']} - {status}")

if __name__ == "__main__":
    while True:
        print("\\n1. Add  2. Show  3. Complete  4. Exit")
        choice = input("Choose: ")
        if choice == "1":
            add_task(input("Task: "))
        elif choice == "2":
            show_tasks()
        elif choice == "3":
            complete_task(int(input("Task number: ")) - 1)
        elif choice == "4":
            break
''',

    "quiz_app": '''QUESTIONS = [
    ("What is 5 + 7?", "12"),
    ("What language is used for this project?", "python"),
    ("How many bits are in a byte?", "8"),
]

def run_quiz():
    score = 0
    for question, answer in QUESTIONS:
        if input(question + " ").strip().lower() == answer:
            print("Correct!")
            score += 1
        else:
            print("Incorrect!")
    print(f"Score: {score}/{len(QUESTIONS)}")

if __name__ == "__main__":
    run_quiz()
''',

    "unit_converter": '''def km_to_miles(km):
    return km * 0.621371

def miles_to_km(miles):
    return miles / 0.621371

if __name__ == "__main__":
    value = float(input("Distance: "))
    unit = input("Convert from KM or MI? ").upper()
    if unit == "KM":
        print(km_to_miles(value), "miles")
    elif unit == "MI":
        print(miles_to_km(value), "km")
    else:
        print("Invalid unit")
'''
}

def generate_daily_work(project_name):
    if project_name not in PROJECTS:
        raise ValueError(f"Unknown project: {project_name}")

    today = date.today().isoformat()
    folder = Path("daily") / today / project_name
    folder.mkdir(parents=True, exist_ok=True)

    source = folder / "main.py"
    if not source.exists():
        source.write_text(PROJECTS[project_name], encoding="utf-8")

    readme = folder / "README.md"
    if not readme.exists():
        readme.write_text(
            f"# {project_name.replace('_', ' ').title()}\\n\\n"
            "A small runnable Python project.\\n\\n"
            "## Run\\n\\n"
            "```bash\\npython main.py\\n```\\n",
            encoding="utf-8"
        )

    print(f"Generated {project_name} for {today}.")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python daily.py <project_name>")
    generate_daily_work(sys.argv[1])
