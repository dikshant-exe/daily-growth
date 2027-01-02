import argparse,json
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
