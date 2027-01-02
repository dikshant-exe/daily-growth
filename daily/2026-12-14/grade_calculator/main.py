import argparse
def main():
    p=argparse.ArgumentParser(description="Weighted grade calculator"); p.add_argument("--score",nargs=2,action="append",metavar=("MARK","WEIGHT"),required=True); a=p.parse_args()
    total=weight=0.0
    for mark,wt in a.score:
        mark,wt=float(mark),float(wt)
        if not 0<=mark<=100 or wt<=0: raise ValueError("Marks must be 0-100 and weights must be positive.")
        total+=mark*wt; weight+=wt
    result=total/weight
    band="A" if result>=90 else "B" if result>=80 else "C" if result>=70 else "D" if result>=60 else "F"
    print(f"Weighted result: {result:.2f}%\nLetter band: {band}\nTotal weight: {weight:g}")
if __name__=="__main__": main()
