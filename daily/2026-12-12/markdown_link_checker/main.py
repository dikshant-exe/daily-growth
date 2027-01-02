import argparse,re
from pathlib import Path
from urllib.parse import unquote
PATTERN=re.compile(r"!??\[[^\]]*\]\(([^)]+)\)")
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
