import argparse,json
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
