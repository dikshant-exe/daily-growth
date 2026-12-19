import argparse,json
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
