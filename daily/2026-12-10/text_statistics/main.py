import argparse,re
from collections import Counter
from pathlib import Path
STOP=set("the a an and or but is are was were to of in on for with this that it".split())
def main():
    p=argparse.ArgumentParser(description="Analyze a text file"); p.add_argument("file"); a=p.parse_args(); text=Path(a.file).read_text(encoding="utf-8")
    words=re.findall(r"[\w']+",text.lower()); sentences=[s for s in re.split(r"[.!?]+",text) if s.strip()]
    common=Counter(w for w in words if w not in STOP).most_common(10)
    print(f"Characters: {len(text)}\nWords: {len(words)}\nSentences: {len(sentences)}")
    print(f"Average word length: {sum(map(len,words))/len(words):.2f}" if words else "Average word length: 0")
    print(f"Average words per sentence: {len(words)/len(sentences):.2f}" if sentences else "Average words per sentence: 0")
    print("Frequent words:",", ".join(f"{w} ({n})" for w,n in common) or "none")
if __name__=="__main__": main()
