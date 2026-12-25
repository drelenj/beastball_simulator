"""Join H14 bank artifacts, one opening pass per start plus all-launch reliability."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

root, out = map(Path, sys.argv[1:3])
out.mkdir(parents=True,exist_ok=True)

def records(d,name):
    return [r for f in sorted(d.glob("*/"+name+".csv")) for r in csv.DictReader(f.open())]

def emit(name,header,rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([round(x,5) if type(x)==float else x for x in row])

def avg(g,k):
    return mean(float(r[k]) for r in g)

cards, bands, events, regression, wins = [], [], [], [], []
for build in ('old','pass','pace','final','clean'):
    folder=root/build
    if not folder.exists(): continue
    for d in sorted(folder.iterdir()):
        if build=='final' and d.name in ('nofake','carrier','carrier2','defence','defence2'): continue
        plays=records(d,'plays')
        counts=Counter(r['end'] for r in plays)
        target='tackle' if d.name in ('t2','tl','pair','carrier','carrier2','defence','defence2') else 'goal' if d.name=='solo' else 'target'
        if d.name not in ('a','c','jog','single','park','chase','nofake','g'):
            regression.append([build,d.name,len(plays),target,counts[target],counts[target]/len(plays),str(dict(sorted(counts.items())))])
            continue
        if d.name=='g':
            for n in range(8):
                rows=[r for r in records(d,'windows') if int(r['card'])*2+int(r['receiver'])==n]
                if rows:
                    wins.append([n,len(rows),sum(float(x['on_clock'])<=1 for x in rows),avg(rows,'on_clock')])
            continue
        v={r['seed']:r for r in records(d,'value')}
        shots=defaultdict(list)
        for r in records(d,'thrown'):
            if r['seed'] in v:
                shots[r['seed']].append(dict(r,catch='none',arm=build,control=d.name,card=v[r['seed']]['card']))
        for r in records(d,'training'):
            for x in shots[r['seed']]:
                if r['ms']==x['ms']: x['man']=r['partner']
        for r in records(d,'caught'):
            prior=[x for x in shots[r['seed']] if int(x['ms'])<=int(r['ms'])]
            if prior: prior[-1]['catch']=r['outcome']
        pool=[r for a in shots.values() for r in a]
        for r in pool:
            events.append([r.get(k,'') for k in 'arm control seed card ms man arc distance belief catch'.split()])
        for n in ['all','0','1','2','3']:
            starts=[k for k,r in v.items() if n in ('all',r['card'])]
            first=[shots[k][0] for k in starts if shots[k]]
            if not first: continue
            cards.append([build,d.name,n,len(starts),len(first),sum(r['catch']=='target' for r in first),sum(r['catch']=='other' for r in first),avg(first,'belief'),mean(r['catch']=='target' for r in first),sum(r.get('man')=='A:02' for r in first),sum(r.get('man')=='A:02' and r['catch']=='target' for r in first)])
        groups=defaultdict(list)
        for r in pool:
            groups['all'].append(r)
            groups['card'+r['card']].append(r)
            groups['decile'+str(min(9,int(float(r['belief'])*10)))].append(r)
        for k,g in sorted(groups.items()):
            p=avg(g,'belief')
            actual=mean(r['catch']=='target' for r in g)
            bands.append([build,d.name,k,len(g),p,actual,p-actual])
for name,header,rows in (
 ('cards','build arm card starts first_throws intended other forecast caught_per_throw A02_thrown A02_caught',cards),
 ('calibration','build arm group throws believed caught error',bands),
 ('passes','build arm seed card ms receiver arc metres believed outcome',events),
 ('regression','build drill n outcome count rate endings',regression),
 ('timing','route n on_time mean_error_m',wins)):
    emit(name,header,rows)

def read(name,table='cv1'):
    return list(csv.DictReader((root/name/(table+'.csv')).open()))

if (root/'release/release.csv').exists():
    rl=read('release','release')
    table=[]
    for gap in ['all',1,2.2,3.1]:
        for rating in (['all'] if gap=='all' else [.5,.7,.9]):
            def group(f):
                return {(r['seed'],r['foot']):r for r in rl if int(r['allow'])==f and (gap=='all' or (float(r['cushion'])==gap and float(r['rating'])==rating))}
            a,b=group(0),group(1)
            if not a or a.keys()!=b.keys(): continue
            dif=[float(b[k]['value'])-float(a[k]['value']) for k in a]
            sales=[d for d,k in zip(dif,a) if int(b[k]['sales'])]
            loss=[d for d in sales if d<0]
            table.append([gap,rating,len(a),avg(a.values(),'sep'),avg(b.values(),'sep'),avg(a.values(),'contact'),avg(b.values(),'contact'),avg(a.values(),'value'),avg(b.values(),'value'),mean(dif),len(sales),sum(x>0 for x in sales),len(loss),mean(loss or [0])])
    emit('release','gap defender_rating pairs sep_off sep_on contact_off contact_on net_off net_on change used won lost mean_loss',table)

if (root/'eyes/cv1.csv').exists():
    cv=[]
    for key in ['oldcv','blind','eyes']:
        groups=defaultdict(list)
        for r in read(key):
            if float(r['cushion'])>0:
                groups[int(r['route']),float(r['rating'])].append(r)
        for (route,rating),rows in sorted(groups.items()):
            cv.append([key,route,rating,len(rows),avg(rows,'sep'),avg(rows,'goal_side')])
    emit('coverage','build route rating n sep goal_side',cv)

# Pair the complete play, including play after initial catches, by seed.
def paired(data):
    return {r['seed']:r for r in data}
from statistics import median, stdev
def estimate(x):
    return [mean(x),1.96*stdev(x)/len(x)**.5] if len(x)>1 else []
pairs=[]
for one,two in [('old/c','pace/c'),('old/c','final/c'),('clean/nofake','final/c')]:
    a,b=[paired(records(root/f,'value')) for f in (one,two)]
    keys=sorted(a.keys()&b.keys())
    if len(keys)>1:
        outcomes=[]
        for f in (one,two):
            outcomes.append({r['seed'] for r in records(root/f,'caught') if r['outcome']=='target'})
        delta=[float(b[k]['ep'])-float(a[k]['ep']) for k in keys]
        pairs.append([one,two,len(keys),*estimate(delta),*estimate([int(k in outcomes[1])-int(k in outcomes[0]) for k in keys]),sum(x>0 for x in delta),sum(x<0 for x in delta)])
emit('paired','control intervention n ep_change half95 intended_any_change half95_catches better worse',pairs)
sales=[]
for d in sorted((root/'final').glob('*'))+sorted((root/'clean').glob('*')):
    if d.name in ('carrier','carrier2','defence','defence2','nofake') and d.parent.name=='final': continue
    rows=records(d,'offers')
    ids={r['seed'] for r in rows}
    if not ids:continue
    sold={r['seed'] for r in rows if int(r['sales'])>0}
    sales.append([d.parent.name,d.name,len(ids),len(sold),sum(int(r['sales']) for r in rows)])
emit('shows','build fixture starts used_starts attempts',sales)
timings=[]
for key in ('base','front'):
    costs=[]
    for name in ('basecpu','cx_minute'):
        vals=[float(next(csv.DictReader(f.open()))['cpu_s']) for f in sorted(root.glob(name+key+'?.csv')) if f.stat().st_size]
        if vals: costs.append(median(vals))
    if len(costs)==2: timings.append([key,*costs,costs[1]/costs[0]])
emit('cpu','scene reference_cpu_s build_cpu_s ratio',timings)
contrast=[]
controls=('old/c','old/park','old/chase','old/single','pass/c','pace/c','pace/a','final/c')
for key in controls:
    d=root/key
    cards={r['seed'] for r in records(d,'value') if r['card']=='0'}
    first={r['seed']:r for r in reversed(records(d,'training')) if r['seed'] in cards}
    catches={r['seed']:r for r in reversed(records(d,'caught')) if r['seed'] in cards}
    pairing={i for i in cards if int(i)%100000<=2}
    go={i for i,r in first.items() if r['partner']=='A:02'}
    launch=[r for r in records(d,'spots') if r['id']=='A:02' and r['event']=='throw' and r['seed'] in go and r['ms']==first[r['seed']]['ms']]
    if cards:
        contrast.append([key,len(cards),len(first),len(pairing),sum(catches.get(i,{}).get('outcome')=='target' for i in pairing),len(go),avg(launch,'x') if launch else '',avg(launch,'vx') if launch else '',sum(r['choice']=='21' for r in launch)])
emit('contrast','fixture starts first_throws paired_n paired_target go x vx meet',contrast)
impacts=[]
for build in ('old','clean','final'):
    for case in ('pl1','duo','cal'):
        rows=records(root/build/case,'live_catch')
        if rows:
            impacts.append([build,case,len(rows),sum(x['first'].endswith('_hand') for x in rows),sum(x['first'].endswith('_body') for x in rows),sum(x['first']=='none' for x in rows)])
emit('touch','build fixture records hands bodies untouched',impacts)

# Win/loss counts use the same absolute seed, including the staggered pair.
rates=[]
for trial in ('tl','pair','pl1','cal','duo','t2','solo'):
    def result(build,name):
        rows=records(root/build/name,'plays')
        return {r['seed']:r['end'] for r in rows}
    ref=result('old',trial)
    test=result('final',trial)
    outcome='goal' if trial=='solo' else 'tackle' if trial in ('tl','pair','t2') else 'target'
    for fixture in ([trial,'carrier','defence'] if trial=='tl' else
                    [trial,'carrier2','defence2'] if trial=='pair' else [trial]):
        for build in ('clean','final'):
            alt=result(build,fixture)
            if not alt or (fixture!=trial and build=='final'):continue
            assert ref.keys()==alt.keys()
            delta=[int(alt[k]==outcome)-int(ref[k]==outcome) for k in ref]
            rates.append([trial,build,fixture,outcome,len(delta),delta.count(1),delta.count(-1),*estimate(delta)])
emit('changes','base_fixture build trial outcome pairs gained lost difference half95',rates)
