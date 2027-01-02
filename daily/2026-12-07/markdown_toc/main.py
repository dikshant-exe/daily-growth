import argparse,re
from pathlib import Path
def slug(text):
    text=re.sub(r"[^w -]","",text.lower()); return re.sub(r" +","-",text.strip())
def main():
    p=argparse.ArgumentParser(description="Generate a Markdown table of contents"); p.add_argument("file"); a=p.parse_args(); lines=Path(a.file).read_text(encoding="utf-8").splitlines(); items=[]
    for line in lines:
        m=re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$",line)
        if m: items.append((len(m.group(1)),m.group(2).strip()))
    if not items: print("No headings found."); return
    print("## Table of Contents\n")
    for level,title in items: print("  "*(level-1)+f"- [{title}](#{slug(title)})")
if __name__=="__main__": main()
