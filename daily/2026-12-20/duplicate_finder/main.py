import argparse,hashlib
from collections import defaultdict
from pathlib import Path
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser(description="Report duplicate files without deleting them"); p.add_argument("folder",nargs="?",default="."); groups=defaultdict(list)
    for file in Path(p.parse_args().folder).expanduser().rglob("*"):
        if file.is_file(): groups[(file.stat().st_size,digest(file))].append(file)
    duplicates=[files for files in groups.values() if len(files)>1]
    for i,files in enumerate(duplicates,1):
        print(f"\nDuplicate group {i}:")
        for file in files: print(" ",file)
    print(f"\nFound {len(duplicates)} duplicate group(s). No files were changed.")
if __name__=="__main__": main()
