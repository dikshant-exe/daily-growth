import argparse,json,random
from pathlib import Path
FILE=Path("flashcards.json")
def load(): return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []
def main():
    p=argparse.ArgumentParser(description="Flashcard practice"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("add"); a.add_argument("question"); a.add_argument("answer"); s.add_parser("quiz"); x=p.parse_args(); cards=load()
    if x.cmd=="add":
        if not x.question.strip() or not x.answer.strip(): raise ValueError("Question and answer are required.")
        cards.append({"question":x.question,"answer":x.answer}); FILE.write_text(json.dumps(cards,indent=2),encoding="utf-8"); print(f"Saved {len(cards)} card(s).")
    else:
        if not cards: print("No cards yet. Add one first."); return
        random.shuffle(cards); score=0
        for card in cards:
            input("\n"+card["question"]+"\nPress Enter to reveal the answer...")
            print("Answer:",card["answer"])
            if input("Did you get it right? [y/N] ").strip().lower()=="y": score+=1
        print(f"Score: {score}/{len(cards)}")
if __name__=="__main__": main()
