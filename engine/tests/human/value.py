"""Generate or verify the provisional CX-H3 starting surface."""
import math
import sys
from pathlib import Path
from itertools import product

def gross(x, offset=0, count=0, phase=0, low=False):
    d = math.hypot(100-x, .6*offset)
    return (5.2*math.exp(-d/38)*(1,.75,.48)[count]
            * (.93 if phase in (1,2) else 1)
            * (math.exp(-(100-x)/45) if low else 1))

def table():
    yield "cx-ep/2 PROVISIONAL"
    for phase, count, clock, lane in product(range(4),range(3),range(2),range(3)):
        offset=(5.25,15.75,28)[lane]
        for i in range(20):
            x=5*i+2.5
            g=gross(x,offset,count,phase,clock==0)
            p=min(.95,g/4.6)
            # New possession starts with a fresh clock and count.
            net=g-(p*gross(40)+(1-p)*gross(100-x,offset))
            yield f"{phase} {count} {clock} {lane} {i} {g:.12f} {net:.12f}"

path=Path(__file__).resolve().parents[2]/'rules/epv-v2.txt'
if '--write' in sys.argv:
    path.write_text('\n'.join(table())+'\n')
assert path.read_text().splitlines()==list(table())
seen={}
for row in path.read_text().splitlines()[1:]:
    phase,count,t,lane,i,g,n=map(float,row.split())
    for k,x in enumerate((g,n)):
        key=(phase,count,t,lane,i,k)
        if i: assert x>=seen[phase,count,t,lane,i-1,k]
        if t: assert x>=seen[phase,count,0,lane,i,k]
        seen[key]=x
