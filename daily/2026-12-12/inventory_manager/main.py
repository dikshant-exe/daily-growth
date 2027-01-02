import argparse,json
from pathlib import Path
FILE=Path("inventory.json")
def load(): return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []
def save(items): FILE.write_text(json.dumps(items,indent=2),encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description="Local inventory manager"); s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("add"); a.add_argument("name"); a.add_argument("quantity",type=int); a.add_argument("price",type=float)
    u=s.add_parser("adjust"); u.add_argument("name"); u.add_argument("delta",type=int)
    l=s.add_parser("list"); l.add_argument("--low",type=int,default=5); x=p.parse_args(); items=load()
    if x.cmd=="add":
        if not x.name.strip() or x.quantity<0 or x.price<0: raise ValueError("Invalid product details.")
        if any(i["name"].casefold()==x.name.casefold() for i in items): raise ValueError("Product already exists.")
        items.append({"name":x.name,"quantity":x.quantity,"price":x.price}); save(items); print("Product added.")
    elif x.cmd=="adjust":
        item=next((i for i in items if i["name"].casefold()==x.name.casefold()),None)
        if item is None: raise ValueError("Product not found.")
        if item["quantity"]+x.delta<0: raise ValueError("Stock cannot become negative.")
        item["quantity"]+=x.delta; save(items); print("Updated quantity:",item["quantity"])
    else:
        for i in items:
            if i["quantity"]<=x.low: print(f"LOW  {i['name']}: {i['quantity']} units")
            else: print(f"OK   {i['name']}: {i['quantity']} units")
        print(f"Inventory value: {sum(i['quantity']*i['price'] for i in items):.2f}")
if __name__=="__main__": main()
