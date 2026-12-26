import argparse,csv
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
        print(f"\n{key}: missing={len(vals)-len(present)}, unique={len(set(present))}")
        if nums and len(nums)==len(present): print(f"  numeric min={min(nums):g}, max={max(nums):g}, mean={sum(nums)/len(nums):g}")
if __name__=="__main__": main()
