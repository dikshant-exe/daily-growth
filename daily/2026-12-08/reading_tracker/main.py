import argparse,json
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
