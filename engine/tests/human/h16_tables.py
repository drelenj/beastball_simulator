"""Paired observations. Argument is the directory containing extracted banks."""
import csv,sys,statistics as st
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1])
out=Path('audit/native/cx/h16')
out.mkdir(exist_ok=True)
def load(d,n):
 return [r for f in sorted((root/d).glob('*/'+n+'.csv')) for r in csv.DictReader(f.open())]
def keyed(d,n):
 return {r['seed']:r for r in reversed(load(d,n))}
def write(n,h,rows):
 with (out/(n+'.csv')).open('w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(h.split())
  w.writerows([[round(x,6) if isinstance(x,float) else x for x in r] for r in rows])
def delta(d):
 m=st.mean(d)
 e=1.96*st.stdev(d)/len(d)**.5
 return [m,m-e,m+e]
def approaches(bank):
 first={}
 for r in sorted(load(bank,'arrival'),key=lambda r:(1-int(r['in_step']),float(r['closest_ms'] if int(r['in_step']) else r['gap']))):
  first.setdefault(r['seed'],r)
 return first
def goals(d):
 return {k:int(r['end']=='goal') for k,r in approaches(d).items()}
def compare(base,arms):
 for arm in arms:
  a,b=goals(base),goals(arm)
  assert a.keys()==b.keys() and a
  def catches(d):
   return [r for r in load(d,'spots') if r['event']=='catch' and r['ms']==key[d][r['seed']]['ms']]
  key={d:keyed(d,'caught') for d in (base,arm)}
  assert catches(base)==catches(arm)
  yield [base,arm,len(a),sum(a.values()),sum(b.values()),*delta([b[i]-a[i] for i in a])]
