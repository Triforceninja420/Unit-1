import sys,re; sys.path.insert(0,'.')
from ksym import load_symbol
def pins(lib,name):
    s=load_symbol(lib,name)
    out=[]
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([\d.]+)\)(.*?\(number "[^"]*")', s, re.S):
        nm=re.search(r'\(name "([^"]*)"', m.group(5)).group(1); num=re.search(r'\(number "([^"]*)"', m.group(5)).group(1)
        x,y,a=float(m.group(1)),float(m.group(2)),int(m.group(3))
        out.append((num,nm,x,y,a))
    return out
if __name__=="__main__":
  for lib,name in [a.split(":") for a in sys.argv[1:]]:
    try: print(name, pins(lib,name))
    except Exception as e: print(name,"ERR",e)
