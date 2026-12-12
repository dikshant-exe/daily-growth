from datetime import date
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

def generate_daily_work(project_name):
    if project_name not in PROJECTS:
        raise ValueError(f"Unknown project: {project_name}")
    today=date.today().isoformat()
    folder=Path("daily")/today/project_name
    folder.mkdir(parents=True,exist_ok=True)
    source=folder/"main.py"
    if source.exists(): raise FileExistsError(f"Refusing to overwrite existing project: {folder}")
    details=PROJECTS[project_name]
    source.write_text(details["source"],encoding="utf-8")
    features="\\n".join("- "+item for item in details["features"])
    readme=f"# {project_name.replace('_',' ').title()}\\n\\n{details['description']}\\n\\n## Features\\n\\n{features}\\n\\n## Requirements\\n\\nPython 3.10+; standard library only.\\n\\n## Usage\\n\\nRun python main.py --help to see available commands.\\n"
    (folder/"README.md").write_text(readme,encoding="utf-8")
    print(f"Generated {project_name} for {today}.")

if __name__=="__main__":
    import sys
    if len(sys.argv)!=2: raise SystemExit("Usage: python daily.py <project_name>")
    generate_daily_work(sys.argv[1])
