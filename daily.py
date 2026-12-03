
from datetime import date
from pathlib import Path

PROMPTS = [
    "Build a simple calculator.",
    "Write a Python number guessing game.",
    "Create a password strength checker.",
    "Build a word counter.",
    "Create a temperature converter.",
    "Write a simple to-do list manager.",
    "Build a basic file organizer.",
]

def generate_daily_log():
    today = date.today()
    folder = Path("daily")
    folder.mkdir(exist_ok=True)

    filename = folder / f"{today}.md"

    if filename.exists():
        print("Today's entry already exists!")
        return

    prompt = PROMPTS[today.toordinal() % len(PROMPTS)]

    content = f"""# Daily Growth — {today}

## Today's Challenge

{prompt}

## What I learned

_To be completed._

## Progress

- [ ] Attempt today's challenge
- [ ] Document what I learned
- [ ] Review my progress

---
*Small steps. Consistent progress.*
"""

    filename.write_text(content, encoding="utf-8")
    print(f"Created: {filename}")

if __name__ == "__main__":
    generate_daily_log()
