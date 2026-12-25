from pathlib import Path
import csv,sys,collections as c,statistics as s
def data(d,name):
 return [r for f in d.glob('*/'+name+'.csv') for r in csv.DictReader(f.open())]
def bank(d):
 m={r['seed']:r for r in data(d,'value')}
 for name in ('training','thrown','caught'):
  for r in reversed(data(d,name)):
   m[r['seed']].update(r)
 return m
for a in sys.argv[1:]:
 for d in sorted(Path(a).iterdir()):
  if not list(d.glob('*/value.csv')):continue
  m=bank(d)
  for card in sorted(set(r['card'] for r in m.values())):
   v=[r for r in m.values() if r['card']==card]
   z=[r for r in v if 'belief'in r]
   print(a,d.name,card,len(v),len(z),sum(r.get('outcome')=='target' for r in z),round(s.mean(float(r['belief'])for r in z),3) if z else '-',c.Counter((r.get('partner'),r.get('outcome','miss'))for r in z))
