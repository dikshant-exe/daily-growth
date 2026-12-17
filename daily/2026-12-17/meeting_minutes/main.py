import argparse
from datetime import date
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="Format meeting notes"); p.add_argument("title"); p.add_argument("--attendee",action="append",default=[]); p.add_argument("--notes",required=True); p.add_argument("--output",default="meeting-minutes.md"); a=p.parse_args()
    notes=Path(a.notes).read_text(encoding="utf-8")
    if not a.title.strip(): raise ValueError("Meeting title is required.")
    body=f"# {a.title}\n\n**Date:** {date.today().isoformat()}\n\n## Attendees\n"+("\n".join("- "+x for x in a.attendee) if a.attendee else "- Not recorded")+f"\n\n## Notes\n\n{notes.rstrip()}\n"
    Path(a.output).write_text(body,encoding="utf-8"); print(f"Wrote {a.output}")
if __name__=="__main__": main()
