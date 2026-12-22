"""CX-H4 live tests. All truth joins happen here, outside the policy."""
from pathlib import Path
from collections import Counter, defaultdict
import sys, math, csv, json, shutil
from statistics import mean,median
from zipfile import ZipFile,ZIP_DEFLATED
from h4 import read,out
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'decision'))
from export_play import encode

def write(name,rows):
    with (out/(name+'.csv')).open('w') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)

def ending(x):
    return ('side' if not 0<=float(x['y'])<=70 else 'line') if x['end']=='boundary' else x['end']

def counts(rows):
    c=Counter(ending(r) for r in rows)
    assert not c.keys()-set(reasons), c
    return [c[k] for k in reasons]
reasons='goal tackle side line drive_clock strip ground target loose other'.split()

def clips(folder,label,seeds):
    with ZipFile(out/(label+'.zip'),'w',ZIP_DEFLATED) as z:
        for p in seeds:
            key=p['seed']
            data=encode(folder,key,7 if p['end']=='goal' else 0,1 if label=='solo' else 2,label)
            data['source']['config']='CX-H4 '+label
            for pid in data['trace'][0]['players']:
                assert any(frame['players'][pid]['intent']['decisions'] for frame in data['trace'])
            z.writestr(key+'.json',json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')

def solo(d):
    # Straight-line lower bound to the nearest legal crossing, from rest.
    # Omitting the initial rotation makes the 10% test conservative.
    cells=defaultdict(list)
    p=read(d/'plays.csv')
    for x,y in zip(read(d/'starts.csv'),p,strict=True):
        cells[int(x['x']),int(x['y']),int(x['sideways'])].append(y)
    rows=[['x','y','sideways','n',*reasons,'lower_s','max_s','on_time']]
    for (x,y,facing),plays in sorted(cells.items()):
        dy=max(0,abs(y-35)-math.sqrt(9-1.1296587588499682**2))
        t0=math.hypot(100-x,dy)/8.5
        tau=8.5/10.65
        t=t0
        for _ in range(30): t=t0+tau*(1-math.exp(-t/tau))
        ok=sum(q['end']=='goal' and float(q['ms'])<=1100*t for q in plays)
        rows.append([x,y,facing,len(plays),*counts(plays),t,max(int(z['ms']) for z in plays)/1000,ok])
    assert len(cells)==40 and len(p)==400
    write('solo',rows)
    print(counts(p),sum(r[-1] for r in rows[1:]))
    clips(d,'solo',[p[i] for i in (0,9,13,16,24,29,32,37)])

def dodge(d):
    rows=[['defenders','weight','n',*reasons,'mean_gain_m','median_gap_m','not_closing_fraction']]
    p=read(d/'pursuit.csv')
    for n in (1,2):
        for w in (.5,1,2):
            a=[x for x in p if int(x['n'])==n and float(x['w'])==w]
            assert len(a)==200
            rows.append([n,w,len(a),*counts(a),mean(float(x['x'])-20 for x in a),
                         median(float(x['min_m']) for x in a),sum(int(x['shadow_ms']) for x in a)/sum(int(x['observer_ms']) for x in a)])
    write('dodge',rows)
    shutil.copyfile(d/'pursuit.csv',out/'dodge_trials.csv')

def calibrate(d):
    cells=defaultdict(list)
    rows=[['seed','arc','belief','end','usable_ms','leg_ms','first_delay_ms','gap','reachable','prior_impact','flight_s']]
    arms={r['seed']:r for r in read(d/'live_arms.csv') if r['arm']=='a'}
    launch={r["seed"]:r for r in read(d/"paired.csv")}
    for p,t,s in zip(read(d/'plays.csv'),read(d/'thrown.csv'),read(d/'sighting.csv'),strict=True):
        assert p['seed']==s['seed']==t['seed']
        gap=float(s['nominal_gap'])
        a=int(t['arc'])
        u=int(s['usable_ms'])
        b='none' if u<0 else '0-99' if u<100 else '100-299' if u<300 else '300-599' if u<600 else '600+'
        leg=int(s['arrival_ms'])-int(s['impact_ms'])
        delay=int(s['first_ms'])-int(s['impact_ms']) if u>=0 else -1
        rows.append([p['seed'],a,t['belief'],p['end'],u,leg,delay,gap,arms[p['seed']]['reachable'],int(s['impact_ms'])>0,launch[p['seed']]['flight_s']])
        stage='after' if int(s['impact_ms'])>0 else 'initial'
        for label in ('all',b,stage,stage+' '+b):
            cells[a,label].append(rows[-1])
    write(d.name+'_throws',rows)
    summary=[['arc','ms','n','belief','actual','median_first_delay_ms','median_path_gap_m','reachable',*reasons]]
    for (a,b),group in sorted(cells.items()):
        delays=[r[6] for r in group if r[6]>=0]
        summary.append([a,b,len(group),mean(float(r[2]) for r in group),mean(r[3]=='target' for r in group),
                        median(delays) if delays else '',median(r[7] for r in group),sum(int(r[8]) for r in group),
                        *counts([{'end':r[3]} for r in group])])
    write(d.name,summary)
    for r in summary[1:]:
        if r[1]=='all':print(r)

if __name__=='__main__':
    for arg in sys.argv[1:]:
        d=Path(arg)
        if d.name=='solo':solo(d)
        elif d.name=='dodge':dodge(d)
        elif d.name=='w7':
            p=read(d/'plays.csv')
            h={x['seed'] for x in read(d/'pursuit.csv') if int(x['held'])}
            picks=sorted(p,key=lambda x:(x['seed'] not in h,x['end']!='boundary',x['end']=='goal',int(x['seed'])))
            clips(d,'TL1',picks[:12]+[q for q in picks[12:] if q['end']=='goal'][:4])
        elif d.name=='PL1':
            p=read(d/'plays.csv')
            clips(d,'PL1',p[:8])
            for k in ['plays','thrown','live_arms']:shutil.copyfile(d/(k+'.csv'),out/('PL1_'+k+'.csv'))
        else:calibrate(d)
