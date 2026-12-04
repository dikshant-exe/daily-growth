
from datetime import date
from pathlib import Path
import random

PROJECTS = {
    "calculator": "Build a command-line calculator.",
    "password_checker": "Build a password strength checker.",
    "word_counter": "Create a text word counter.",
    "temperature": "Build a temperature converter.",
    "todo": "Create a command-line to-do manager.",
    "number_game": "Build a number guessing game.",
    "unit_converter": "Create a unit conversion tool.",
    "quiz": "Build a Python quiz application.",
}

def generate_daily_work():
    today = date.today()
    root = Path("daily")
    root.mkdir(exist_ok=True)

    random.seed(today.toordinal())

    project_count = random.randint(4, 8)
    selected = random.sample(list(PROJECTS.items()), project_count)

    for name, description in selected:
        folder = root / str(today) / name
        folder.mkdir(parents=True, exist_ok=True)

        readme = folder / "README.md"
        if not readme.exists():
            readme.write_text(
                f"# {name.replace('_', ' ').title()}\n\n"
                f"{description}\n\n"
                "## Status\n\n"
                "- Planned\n"
                "- Implementation to be completed\n",
                encoding="utf-8",
            )

    print(f"Generated {project_count} project plans for {today}.")

if __name__ == "__main__":
    generate_daily_work()
