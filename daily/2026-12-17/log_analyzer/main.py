import argparse,re
from collections import Counter
from pathlib import Path
LEVELS=("ERROR","WARNING","INFO","DEBUG")
def main():
    p=argparse.ArgumentParser(description="Analyze a plain-text application log"); p.add_argument("file"); p.add_argument("--level",choices=LEVELS); a=p.parse_args(); lines=Path(a.file).read_text(encoding="utf-8",errors="replace").splitlines(); counts=Counter(); errors=Counter()
    for line in lines:
        m=re.search(r"\b(ERROR|WARNING|INFO|DEBUG)\b",line.upper())
        if m:
            level=m.group(1); counts[level]+=1
            if level=="ERROR": errors[line.split("ERROR",1)[-1].strip()]+=1
    print(f"Total lines: {len(lines)}")
    for level in LEVELS: print(f"{level}: {counts[level]}")
    if a.level:
        print(f"\nMatching {a.level} lines:")
        for line in lines:
            if re.search(r"\b"+a.level+r"\b",line.upper()): print(line)
    if errors: print("\nFrequent error messages:")
    for msg,n in errors.most_common(5): print(f"{n}x {msg}")
if __name__=="__main__": main()
