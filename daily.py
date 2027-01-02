from datetime import datetime
from zoneinfo import ZoneInfo

# Project templates use Python triple-quoted strings so this module stays executable.
# The scheduled workflow validates and catches up overdue catalogue entries.
from pathlib import Path

PROJECTS = {
"expense_tracker": {
"description": "A CSV-backed expense ledger with validation and category summaries.",
"features": ["Add expenses with category and notes", "List saved transactions", "Summarize totals by category"],
"source": '''import argparse, csv
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
FILE=Path("expenses.csv")
FIELDS=["date","category","amount","note"]
def load():
    if not FILE.exists(): return []
    with FILE.open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))
def add(category,amount,note=""):
    value=Decimal(amount)
    if value<=0 or not category.strip(): raise ValueError("Use a positive amount and a category.")
    row={"date":date.today().isoformat(),"category":category.strip(),"amount":str(value),"note":note}
    exists=FILE.exists()
    with FILE.open("a",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS)
        if not exists: w.writeheader()
        w.writerow(row)
    return row
def main():
    p=argparse.ArgumentParser(description="Local expense ledger"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("add"); a.add_argument("category"); a.add_argument("amount"); a.add_argument("--note",default="")
    s.add_parser("list"); s.add_parser("summary"); x=p.parse_args()
    rows=load()
    if x.cmd=="add": print("Saved:",add(x.category,x.amount,x.note))
    elif x.cmd=="list":
        for r in rows: print("{date} | {category} | {amount} | {note}".format(**r))
    else:
        totals=defaultdict(Decimal)
        for r in rows: totals[r["category"]]+=Decimal(r["amount"])
        for k,v in sorted(totals.items()): print(f"{k}: {v}")
if __name__=="__main__": main()
'''
},
"study_planner": {
"description": "A JSON-backed study planner with due dates, priorities, and completion tracking.",
"features": ["Add dated study tasks", "Sort by deadline and priority", "Mark tasks complete"],
"source": '''import argparse,json
from datetime import date
from pathlib import Path
FILE=Path("study_tasks.json")
PRIORITY={"high":0,"medium":1,"low":2}
def load(): return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []
def save(tasks): FILE.write_text(json.dumps(tasks,indent=2),encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description="Study planner"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("add"); a.add_argument("title"); a.add_argument("--due",required=True); a.add_argument("--priority",choices=PRIORITY,default="medium")
    s.add_parser("list"); d=s.add_parser("done"); d.add_argument("id",type=int); x=p.parse_args(); tasks=load()
    if x.cmd=="add":
        date.fromisoformat(x.due)
        if not x.title.strip(): raise ValueError("Title cannot be empty.")
        task={"id":max((t["id"] for t in tasks),default=0)+1,"title":x.title,"due":x.due,"priority":x.priority,"done":False}
        tasks.append(task); save(tasks); print("Added:",task)
    elif x.cmd=="done":
        task=next((t for t in tasks if t["id"]==x.id),None)
        if task is None: raise ValueError("Task ID not found.")
        task["done"]=True; save(tasks); print("Completed:",task["title"])
    else:
        for t in sorted(tasks,key=lambda t:(t["done"],t["due"],PRIORITY[t["priority"]])):
            print(f"[{'x' if t['done'] else ' '}] #{t['id']} {t['due']} {t['priority']} {t['title']}")
if __name__=="__main__": main()
'''
},
"habit_tracker": {
"description": "A persistent habit log that prevents duplicate daily check-ins and calculates streaks.",
"features": ["Log a habit for a chosen date", "Store check-ins in JSON", "Review totals and current streaks"],
"source": '''import argparse,json
from datetime import date,timedelta
from pathlib import Path
FILE=Path("habits.json")
def load(): return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}
def streak(days):
    done={date.fromisoformat(d) for d in days}; day=date.today()
    if day not in done: day-=timedelta(days=1)
    count=0
    while day in done: count+=1; day-=timedelta(days=1)
    return count
def main():
    p=argparse.ArgumentParser(description="Habit tracker"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("log"); a.add_argument("habit"); a.add_argument("--date",dest="day")
    s.add_parser("summary"); x=p.parse_args(); data=load()
    if x.cmd=="log":
        name=x.habit.strip(); day=x.day or date.today().isoformat(); date.fromisoformat(day)
        if not name: raise ValueError("Habit name cannot be empty.")
        data.setdefault(name,[])
        if day not in data[name]: data[name].append(day); data[name].sort()
        FILE.write_text(json.dumps(data,indent=2),encoding="utf-8"); print("Saved check-in.")
    else:
        for name,days in sorted(data.items()): print(f"{name}: {len(days)} check-ins, {streak(days)} day streak")
if __name__=="__main__": main()
'''
},
"file_audit": {
"description": "A read-only recursive folder inventory showing file extensions and largest files.",
"features": ["Scan a folder recursively", "Count files by extension", "List the ten largest files without modifying anything"],
"source": '''import argparse
from collections import Counter
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="Read-only file inventory"); p.add_argument("folder",nargs="?",default="."); root=Path(p.parse_args().folder).expanduser()
    if not root.is_dir(): raise ValueError("Folder does not exist.")
    files=[f for f in root.rglob("*") if f.is_file()]
    for ext,count in Counter(f.suffix.lower() or "[no extension]" for f in files).most_common(): print(f"{ext}: {count}")
    print(f"\\nScanned {len(files)} files. Largest files:")
    for size,path in sorted(((f.stat().st_size,f) for f in files),reverse=True)[:10]: print(f"{size/1024:.1f} KB  {path}")
    print("Read-only: no files were changed.")
if __name__=="__main__": main()
'''
},
"markdown_link_checker": {
"description": "A Markdown quality checker that reports missing relative file links with line numbers.",
"features": ["Find Markdown files recursively", "Check relative local links", "Ignore web and email links"],
"source": '''import argparse,re
from pathlib import Path
from urllib.parse import unquote
PATTERN=re.compile(r"!??\\[[^\\]]*\\]\\(([^)]+)\\)")
def main():
    p=argparse.ArgumentParser(description="Check local Markdown links"); p.add_argument("folder",nargs="?",default="."); root=Path(p.parse_args().folder).resolve(); issues=[]
    for md in root.rglob("*.md"):
        for n,line in enumerate(md.read_text(encoding="utf-8",errors="replace").splitlines(),1):
            for match in PATTERN.finditer(line):
                target=match.group(1).strip().split()[0].strip("<>")
                if not target or target.startswith(("https://","http://","mailto:","#")): continue
                target=unquote(target.split("#",1)[0])
                if target and not (md.parent/target).resolve().exists(): issues.append((md.relative_to(root),n,target))
    for file,line,target in issues: print(f"{file}:{line}: missing {target}")
    print("No missing local links." if not issues else f"Found {len(issues)} broken link(s).")
if __name__=="__main__": main()
'''
},
"json_csv_tool": {
"description": "A validated converter for JSON arrays of objects and CSV files.",
"features": ["Convert JSON to CSV", "Convert CSV to JSON", "Validate JSON input shape"],
"source": '''import argparse,csv,json
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="JSON and CSV converter"); p.add_argument("direction",choices=["json-to-csv","csv-to-json"]); p.add_argument("source"); p.add_argument("destination"); a=p.parse_args()
    if a.direction=="json-to-csv":
        data=json.loads(Path(a.source).read_text(encoding="utf-8"))
        if not isinstance(data,list) or not all(isinstance(row,dict) for row in data): raise ValueError("Expected a JSON array of objects.")
        fields=list(dict.fromkeys(k for row in data for k in row))
        with Path(a.destination).open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data)
    else:
        with Path(a.source).open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
        Path(a.destination).write_text(json.dumps(rows,indent=2),encoding="utf-8")
    print(f"Converted {a.source} to {a.destination}")
if __name__=="__main__": main()
'''
},
"duplicate_finder": {
"description": "A safe duplicate-file detector using SHA-256 hashes; it never deletes or changes files.",
"features": ["Recursively scan files", "Compare content hashes", "Report duplicate groups only"],
"source": '''import argparse,hashlib
from collections import defaultdict
from pathlib import Path
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser(description="Report duplicate files without deleting them"); p.add_argument("folder",nargs="?",default="."); groups=defaultdict(list)
    for file in Path(p.parse_args().folder).expanduser().rglob("*"):
        if file.is_file(): groups[(file.stat().st_size,digest(file))].append(file)
    duplicates=[files for files in groups.values() if len(files)>1]
    for i,files in enumerate(duplicates,1):
        print(f"\\nDuplicate group {i}:")
        for file in files: print(" ",file)
    print(f"\\nFound {len(duplicates)} duplicate group(s). No files were changed.")
if __name__=="__main__": main()
'''
}
}


PROJECTS.update({
"csv_profiler": {
"description": "A CSV data profiler that reports column types, missing values, unique counts, and numeric ranges.",
"features": ["Inspect CSV headers and row counts", "Measure missing and unique values", "Summarize numeric columns"],
"source": '''import argparse,csv
from collections import Counter
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="Profile a CSV file"); p.add_argument("file"); a=p.parse_args()
    with Path(a.file).open(newline="",encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
    if not rows: print("No data rows found."); return
    print(f"Rows: {len(rows)} | Columns: {len(rows[0])}")
    for key in rows[0]:
        vals=[r.get(key,"") for r in rows]; present=[v for v in vals if v.strip()]
        nums=[]
        for v in present:
            try: nums.append(float(v))
            except ValueError: pass
        print(f"\\n{key}: missing={len(vals)-len(present)}, unique={len(set(present))}")
        if nums and len(nums)==len(present): print(f"  numeric min={min(nums):g}, max={max(nums):g}, mean={sum(nums)/len(nums):g}")
if __name__=="__main__": main()
'''
},
"flashcard_quiz": {
"description": "A local flashcard quiz app with JSON persistence, shuffled questions, and score tracking.",
"features": ["Create question-and-answer cards", "Practice in shuffled order", "Track correct answers in each session"],
"source": '''import argparse,json,random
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
            input("\\n"+card["question"]+"\\nPress Enter to reveal the answer...")
            print("Answer:",card["answer"])
            if input("Did you get it right? [y/N] ").strip().lower()=="y": score+=1
        print(f"Score: {score}/{len(cards)}")
if __name__=="__main__": main()
'''
},
"grade_calculator": {
"description": "A weighted-grade calculator that validates scores and explains each component's contribution.",
"features": ["Accept named assessment scores and weights", "Validate score and weight ranges", "Calculate weighted result and letter band"],
"source": '''import argparse
def main():
    p=argparse.ArgumentParser(description="Weighted grade calculator"); p.add_argument("--score",nargs=2,action="append",metavar=("MARK","WEIGHT"),required=True); a=p.parse_args()
    total=weight=0.0
    for mark,wt in a.score:
        mark,wt=float(mark),float(wt)
        if not 0<=mark<=100 or wt<=0: raise ValueError("Marks must be 0-100 and weights must be positive.")
        total+=mark*wt; weight+=wt
    result=total/weight
    band="A" if result>=90 else "B" if result>=80 else "C" if result>=70 else "D" if result>=60 else "F"
    print(f"Weighted result: {result:.2f}%\\nLetter band: {band}\\nTotal weight: {weight:g}")
if __name__=="__main__": main()
'''
},
"text_statistics": {
"description": "A text analysis utility that measures readability basics, vocabulary, and frequent words.",
"features": ["Count words, sentences, and characters", "Calculate average word and sentence lengths", "Show most frequent words while filtering common stop words"],
"source": '''import argparse,re
from collections import Counter
from pathlib import Path
STOP=set("the a an and or but is are was were to of in on for with this that it".split())
def main():
    p=argparse.ArgumentParser(description="Analyze a text file"); p.add_argument("file"); a=p.parse_args(); text=Path(a.file).read_text(encoding="utf-8")
    words=re.findall(r"[\\w']+",text.lower()); sentences=[s for s in re.split(r"[.!?]+",text) if s.strip()]
    common=Counter(w for w in words if w not in STOP).most_common(10)
    print(f"Characters: {len(text)}\\nWords: {len(words)}\\nSentences: {len(sentences)}")
    print(f"Average word length: {sum(map(len,words))/len(words):.2f}" if words else "Average word length: 0")
    print(f"Average words per sentence: {len(words)/len(sentences):.2f}" if sentences else "Average words per sentence: 0")
    print("Frequent words:",", ".join(f"{w} ({n})" for w,n in common) or "none")
if __name__=="__main__": main()
'''
},
"markdown_toc": {
"description": "A Markdown table-of-contents generator that extracts headings and creates anchor links.",
"features": ["Read heading levels from Markdown", "Create GitHub-style anchor links", "Print a ready-to-paste contents section"],
"source": '''import argparse,re
from pathlib import Path
def slug(text):
    text=re.sub(r"[^w -]","",text.lower()); return re.sub(r" +","-",text.strip())
def main():
    p=argparse.ArgumentParser(description="Generate a Markdown table of contents"); p.add_argument("file"); a=p.parse_args(); lines=Path(a.file).read_text(encoding="utf-8").splitlines(); items=[]
    for line in lines:
        m=re.match(r"^(#{1,6})\\s+(.+?)\\s*#*\\s*$",line)
        if m: items.append((len(m.group(1)),m.group(2).strip()))
    if not items: print("No headings found."); return
    print("## Table of Contents\\n")
    for level,title in items: print("  "*(level-1)+f"- [{title}](#{slug(title)})")
if __name__=="__main__": main()
'''
},
"json_validator": {
"description": "A JSON validation and inspection tool that reports parse errors with useful context.",
"features": ["Validate JSON syntax", "Pretty-print valid JSON", "Optionally check required top-level keys"],
"source": '''import argparse,json
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="Validate and format JSON"); p.add_argument("file"); p.add_argument("--require",action="append",default=[]); p.add_argument("--pretty",action="store_true"); a=p.parse_args()
    try: data=json.loads(Path(a.file).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e: raise SystemExit(f"Invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}")
    if a.require:
        if not isinstance(data,dict): raise SystemExit("Required-key checks need a JSON object at the top level.")
        missing=[k for k in a.require if k not in data]
        if missing: raise SystemExit("Missing required keys: "+", ".join(missing))
    print("Valid JSON.")
    if a.pretty: print(json.dumps(data,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
'''
},
"log_analyzer": {
"description": "A simple log analyzer that counts severity levels and extracts matching lines.",
"features": ["Count ERROR, WARNING, INFO, and DEBUG entries", "Filter output by severity", "Report the most common error messages"],
"source": '''import argparse,re
from collections import Counter
from pathlib import Path
LEVELS=("ERROR","WARNING","INFO","DEBUG")
def main():
    p=argparse.ArgumentParser(description="Analyze a plain-text application log"); p.add_argument("file"); p.add_argument("--level",choices=LEVELS); a=p.parse_args(); lines=Path(a.file).read_text(encoding="utf-8",errors="replace").splitlines(); counts=Counter(); errors=Counter()
    for line in lines:
        m=re.search(r"\\b(ERROR|WARNING|INFO|DEBUG)\\b",line.upper())
        if m:
            level=m.group(1); counts[level]+=1
            if level=="ERROR": errors[line.split("ERROR",1)[-1].strip()]+=1
    print(f"Total lines: {len(lines)}")
    for level in LEVELS: print(f"{level}: {counts[level]}")
    if a.level:
        print(f"\\nMatching {a.level} lines:")
        for line in lines:
            if re.search(r"\\b"+a.level+r"\\b",line.upper()): print(line)
    if errors: print("\\nFrequent error messages:")
    for msg,n in errors.most_common(5): print(f"{n}x {msg}")
if __name__=="__main__": main()
'''
},
"reading_tracker": {
"description": "A JSON-backed reading tracker for books, progress, and finished titles.",
"features": ["Add books with page counts", "Update pages read with validation", "List reading progress and completion status"],
"source": '''import argparse,json
from pathlib import Path
FILE=Path("reading_list.json")
def load(): return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []
def save(data): FILE.write_text(json.dumps(data,indent=2),encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description="Track reading progress"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("add"); a.add_argument("title"); a.add_argument("pages",type=int)
    u=s.add_parser("update"); u.add_argument("id",type=int); u.add_argument("read",type=int)
    s.add_parser("list"); x=p.parse_args(); books=load()
    if x.cmd=="add":
        if x.pages<=0 or not x.title.strip(): raise ValueError("Provide a title and positive page count.")
        book={"id":max((b["id"] for b in books),default=0)+1,"title":x.title,"pages":x.pages,"read":0}; books.append(book); save(books); print("Added:",book["title"])
    elif x.cmd=="update":
        book=next((b for b in books if b["id"]==x.id),None)
        if book is None: raise ValueError("Book ID not found.")
        if not 0<=x.read<=book["pages"]: raise ValueError("Pages read must be between 0 and total pages.")
        book["read"]=x.read; save(books); print(f"Progress: {book['read']}/{book['pages']}")
    else:
        for b in books: print(f"#{b['id']} {b['title']} — {b['read']}/{b['pages']} pages ({100*b['read']/b['pages']:.0f}%)")
if __name__=="__main__": main()
'''
},
"inventory_manager": {
"description": "A small JSON-backed inventory manager with stock updates and low-stock reporting.",
"features": ["Add products with initial stock", "Adjust quantities without allowing negative stock", "Show low-stock items and inventory value"],
"source": '''import argparse,json
from pathlib import Path
FILE=Path("inventory.json")
def load(): return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []
def save(items): FILE.write_text(json.dumps(items,indent=2),encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description="Local inventory manager"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("add"); a.add_argument("name"); a.add_argument("quantity",type=int); a.add_argument("price",type=float)
    u=s.add_parser("adjust"); u.add_argument("name"); u.add_argument("delta",type=int)
    l=s.add_parser("list"); l.add_argument("--low",type=int,default=5); x=p.parse_args(); items=load()
    if x.cmd=="add":
        if not x.name.strip() or x.quantity<0 or x.price<0: raise ValueError("Invalid product details.")
        if any(i["name"].casefold()==x.name.casefold() for i in items): raise ValueError("Product already exists.")
        items.append({"name":x.name,"quantity":x.quantity,"price":x.price}); save(items); print("Product added.")
    elif x.cmd=="adjust":
        item=next((i for i in items if i["name"].casefold()==x.name.casefold()),None)
        if item is None: raise ValueError("Product not found.")
        if item["quantity"]+x.delta<0: raise ValueError("Stock cannot become negative.")
        item["quantity"]+=x.delta; save(items); print("Updated quantity:",item["quantity"])
    else:
        for i in items:
            if i["quantity"]<=x.low: print(f"LOW  {i['name']}: {i['quantity']} units")
            else: print(f"OK   {i['name']}: {i['quantity']} units")
        print(f"Inventory value: {sum(i['quantity']*i['price'] for i in items):.2f}")
if __name__=="__main__": main()
'''
},
"meeting_minutes": {
"description": "A meeting-notes formatter that turns plain text notes into a structured Markdown record.",
"features": ["Capture meeting title, date, attendees, and notes", "Generate consistent Markdown output", "Keep the original notes unchanged"],
"source": '''import argparse
from datetime import date
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="Format meeting notes"); p.add_argument("title"); p.add_argument("--attendee",action="append",default=[]); p.add_argument("--notes",required=True); p.add_argument("--output",default="meeting-minutes.md"); a=p.parse_args()
    notes=Path(a.notes).read_text(encoding="utf-8")
    if not a.title.strip(): raise ValueError("Meeting title is required.")
    body=f"# {a.title}\\n\\n**Date:** {date.today().isoformat()}\\n\\n## Attendees\\n"+("\\n".join("- "+x for x in a.attendee) if a.attendee else "- Not recorded")+f"\\n\\n## Notes\\n\\n{notes.rstrip()}\\n"
    Path(a.output).write_text(body,encoding="utf-8"); print(f"Wrote {a.output}")
if __name__=="__main__": main()
'''
}
})

def generate_daily_work(project_name):
    if project_name not in PROJECTS:
        raise ValueError(f"Unknown project: {project_name}")
    today=datetime.now(ZoneInfo("Asia/Kathmandu")).date().isoformat()
    folder=Path("daily")/today/project_name
    folder.mkdir(parents=True,exist_ok=True)
    source=folder/"main.py"
    if source.exists(): raise FileExistsError(f"Refusing to overwrite existing project: {folder}")
    details=PROJECTS[project_name]
    source.write_text(details["source"],encoding="utf-8")
    features="\n".join("- "+item for item in details["features"])
    readme=f"# {project_name.replace('_',' ').title()}\n\n{details['description']}\n\n## Features\n\n{features}\n\n## Requirements\n\nPython 3.10+; standard library only.\n\n## Usage\n\nRun python main.py --help to see available commands.\n"
    (folder/"README.md").write_text(readme,encoding="utf-8")
    print(f"Generated {project_name} for {today}.")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate one Daily Growth project for today's Nepal date."
    )
    parser.add_argument(
        "project",
        choices=sorted(PROJECTS),
        help="Project template to generate.",
    )
    args = parser.parse_args()
    generate_daily_work(args.project)
