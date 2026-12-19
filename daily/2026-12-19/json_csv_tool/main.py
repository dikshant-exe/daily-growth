import argparse,csv,json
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
