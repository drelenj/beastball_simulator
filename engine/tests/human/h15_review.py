"""Read plant and launch records from the H14 controls."""
import csv,sys,math,statistics as st
from pathlib import Path
root=Path(sys.argv[1])
def rows(group,table):
    for p in sorted((root/group).glob('*/'+table+'.csv')):
        with p.open() as f:
            yield from csv.DictReader(f)
def first(group,table):
    out={}
    for r in rows(group,table):out.setdefault(r['seed'],r)
    return out
ref=first('step','thrown')
for g in ['step','marking','receivers','meet','timetable']:
    c=first(g,'caught')
    t=first(g,'thrown')
    q=first(g,'training')
    print(g,len(t),sum(v['outcome']=='target' for v in c.values()),sum(v['partner']=='A:00' for v in q.values()),'same launch',sum(ref.get(k)==v for k,v in t.items()))
last={}
bank=[]
wrap=lambda a:math.remainder(a,2*math.pi)
for r in rows('real','plants'):
    k=r['seed'],r['id']
    p=last.get(k)
    last[k]=r
    if p and int(r['index'])==int(p['index'])+1 and abs(int(r['ms'])-int(p['ms'])-int(p['period']))<=1:
        h=float(p['heading'])
        bank.append((int(k[0])>=105600000,int(p['look']),wrap(float(p['shoulder'])-h),wrap(float(r['heading'])-h)))
for look in [0,1]:
    train,test=([(x,y) for held,l,x,y in bank if l==look and held==b] for b in [0,1])
    if not train or not test: continue
    w=sum(x*y for x,y in train)/sum(x*x for x,y in train)
    print('look',look,len(train),len(test),'slope',w,'test rms deg velocity / shoulder / combined',*[math.degrees(math.sqrt(st.mean(wrap(y-a*x)**2 for x,y in test))) for a in [0,1,min(1,max(0,w))]])
