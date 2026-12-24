"""Analyze ladder outputs from h8_run.sh. Use explicit, disjoint offsets."""
from collections import Counter, defaultdict
import csv,sys,os,math
from pathlib import Path
from statistics import mean, median, stdev
root=Path(os.environ['W'])
out=Path('audit/native/cx/h8')

def records(path):
    with path.open() as f:
        for row in csv.DictReader(f):
            for k,x in row.items():
                try: row[k]=float(x)
                except ValueError: pass
            row['seed']=int(row['seed'])
            yield row

def data(tag,group):
    a=[]
    for d in sorted((root/tag).glob(group+'[0-9]*')):
        if not d.is_dir() or len(d.name)>len(group)+6:continue
        ds={r['seed']:r for r in records(d/'plays.csv')}
        for file in ['path','thrown','paired','sighting','leads','live_catch']:
            for x in records(d/(file+'.csv')):
                r=ds[x['seed']]
                for k,v in x.items():
                    if k not in r:r[k]=v
        for r in ds.values():
            r['ok']=int(r['end']=='target')
            r['events']=[]
        if (d/'appointments.csv').exists():
            for x in records(d/'appointments.csv'):
                ds[x['seed']]['events'].append(x)
        a.extend(ds.values())
    assert len(a)==len(set(x['seed'] for x in a)) and a
    return a

def cell(a,r=-1,g=-1):
    return [x for x in a if r in (-1,x['route']) and g in (-1,x['gap'])]
def detail(a):
    for r in range(3):
        z=cell(a,r)
        print(r,*[sum(x['ok'] for x in cell(z,g=g)) for g in (5,10,15,20)],sum(x['ok'] for x in z),round(mean(x['belief'] for x in z)*100,2))
    z=[x for x in a if x['route'] and x['gap']>=15]
    print(len(z),sum(x['ok'] for x in z),Counter(x['end'] for x in a),Counter(int(x['arc']) for x in z))

def trace(a):
    for x in a:
        if x['seed'] not in (320012,320060,320072,330009): continue
        print(x['seed'],x['end'],x['first'],'release',x['release_ms'],'call',x['delivery'],'floor',x['bounce_ms'])
        for e in x['events']:
            if e['id']=='A:00' and e['ms']>=x['release_ms']:
                print('%4d %2d x%.1f z%.2f dt%.2f floor%.2f shoulder%.2f motor%.2f'%(e['ms'],e['family'],e['x'],e['z'],e['chosen_s'],e['falls'],e['shoulder_s'],(e['prior_ms']-e['ms'])/1000))

def fit(a):
    # Reached = a physical hand or body contact. Compare each leg
    # across the entire training bank. Closest palm time can precede
    # a real contact on the rebound, so use the actual impact clock.
    assert len(a)==576 and all(x['passes']==1 for x in a)
    z=[x for x in a if x['first']!='none']
    counts=[]
    for hop in (False,True):
        b=[x for x in z if (0<x['bounce_ms']<x['flight_ms'])==hop]
        counts += [sum(x['ok'] for x in b),len(b)]
    print('first and rebound',counts,'ratio',counts[2]*counts[1]/(counts[3]*counts[0]))
    Path('engine/rules/reception-v1.txt').write_text(
        'reception/1 '+' '.join(map(str,counts))+'\n')

if __name__=='__main__':
    for arg in sys.argv[1:]:
        tag,group=arg.split('/')
        a=data(tag,group)
        if group=='fit': fit(a)
        elif group in ('lead','dev','gate'):
            detail(a)
            if group=='dev':trace(a)
        else: print(arg,len(a),Counter(i['end'] for i in a))
