import argparse
from collections import Counter
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description="Read-only file inventory"); p.add_argument("folder",nargs="?",default="."); root=Path(p.parse_args().folder).expanduser()
    if not root.is_dir(): raise ValueError("Folder does not exist.")
    files=[f for f in root.rglob("*") if f.is_file()]
    for ext,count in Counter(f.suffix.lower() or "[no extension]" for f in files).most_common(): print(f"{ext}: {count}")
    print(f"\nScanned {len(files)} files. Largest files:")
    for size,path in sorted(((f.stat().st_size,f) for f in files),reverse=True)[:10]: print(f"{size/1024:.1f} KB  {path}")
    print("Read-only: no files were changed.")
if __name__=="__main__": main()
