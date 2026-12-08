QUESTIONS = [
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
