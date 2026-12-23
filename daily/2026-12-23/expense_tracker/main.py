import argparse, csv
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
