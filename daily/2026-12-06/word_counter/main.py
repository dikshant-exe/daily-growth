from collections import Counter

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
