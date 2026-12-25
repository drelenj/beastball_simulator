"""python engine/tests/human/h15_tables.py INPUT OUTPUT. Paired by seed."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, stdev

root, out = map(Path,sys.argv[1:])
root = root.resolve()
def load(d,k):
    with (root/d/(k+'.csv')).open() as f:
        return list(csv.DictReader(f))

def emit(name,header,rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows([[round(x,7) if isinstance(x,float) else x for x in r] for r in rows])

def diff(a,b):
    assert a.keys()==b.keys()
    d=[b[i]-a[i] for i in a]
    h=1.96*stdev(d)/len(d)**.5
    return [len(d),mean(a.values()),mean(b.values()),mean(d),mean(d)-h,mean(d)+h]

def cv(d):
    return {int(r['seed']):r for r in load(d,'cv1') if float(r['cushion'])}

def pick(bank,route,k='sep',rating=None):
    return {i:float(r[k]) for i,r in bank.items() if int(r['route']) in route and
            (rating is None or rating==float(r['rating']))}

banks=[cv('holdold'),cv('holdnew')]
stats=[]
for name,route in [('short',[0,2,3,5]),('deep',[1,4])]+[(n,[i]) for i,n in enumerate('slant go out dig post curl'.split())]:
    for label,k,level in [('gap','sep',None),('goal_side','goal_side',None)]+[(str(v),'sep',v) for v in [.5,.7,.9]]:
        stats.append([name,label,*diff(*(pick(b,route,k,level) for b in banks))])
    effects=[]
    for b in banks:
        lo,hi=[pick(b,route,'sep',x) for x in [.5,.9]]
        effects.append({i:lo[i]-hi[i+400] for i in lo})
    stats.append([name,'rating_gradient',*diff(*effects)])
emit('cv','route measure n H14 H15 change low95 high95',stats)
rev=[]
for name,d in [('H14','basecv'),('H15','holdnew')]:
    for drill in ['comeback','two-bend']:
        for level in [.5,.7,.9]:
            g=[r for r in load(d,'reversals') if r['drill']==drill and float(r['rating'])==level]
            assert len(g)==48 and all(int(r['break_ms'])>0 for r in g)
            times=[int(r['lag_ms']) for r in g if int(r['lag_ms'])>=0]
            rev.append([name,drill,level,len(g),mean(float(r['peak_overrun_m']) for r in g),len(times),mean(times) if times else 'NA',mean(float(r['end_gap_m']) for r in g)])
emit('reversals','build drill rating n mean_overrun_m reversed mean_lag_ms_among_reversed end_gap_m',rev)

def get(d,k):
    return [r for q in sorted((root/d).iterdir()) for r in load(q,k)]
def launches(d):
    v={r['seed']:r for r in get(d,'value')}
    shots=defaultdict(list)
    for r in get(d,'thrown'):
        shots[r['seed']].append(dict(r,card=v[r['seed']]['card'],outcome='none'))
    for r in get(d,'caught'):
        prior=[x for x in shots[r['seed']] if int(x['ms'])<=int(r['ms'])]
        if prior:prior[-1]['outcome']=r['outcome']
    # H14 and the paired H15 bank still allowed post-catch tackles
    # in the sack column. Preserve those flags in the play audit.
    for seed, r in v.items():
        r['recorded_sack']=r['sack']
        if shots[seed]:
            r['sack']='0'
    return v,shots

cpu=[]
for fixture in ['base','front']:
    for version,prefix in [('H14','old'),('H15','new')]:
        rows=[load('.',f'cost-{prefix}-{fixture}-{i}')[0] for i in range(1,4)]
        vals=[float(r['cpu_s']) for r in rows]
        cpu.append([version,fixture,rows[0]['seconds'],rows[0]['decisions'],*vals,sorted(vals)[1]])
emit('cpu','version fixture simulation_s decisions cpu_s1 cpu_s2 cpu_s3 median',cpu)
if (root/'q'/'gaits.csv').exists():
    gaits=load('q','gaits')
    assert len(gaits)==2592
    modes=[]
    for route in '012345':
        for level in [.5,.7,.9]:
            g=[r for r in gaits if r['route']==route and float(r['rating'])==level]
            modes.append([route,level,*[sum(int(r[m+'_ms']) for r in g) for m in
                                        ('hold','pedal','shuffle','open','run')]])
    emit('gaits','route rating hold_ms pedal_ms shuffle_ms open_ms run_ms',modes)
controls=[]
events=[]
for g in ['frozen','flight','reserve','passer','routes','step','marking','receivers','meet','timetable']:
    if not (root/'before'/g).exists(): continue
    v,t=launches('before/'+g)
    a=[q[0] for q in t.values() if q]
    assert len(v)==72
    offers={(x['seed'],x['ms']):x for x in get('before/'+g,'training')}
    touches={(x['seed'],x['release_ms']):x for x in get('before/'+g,'live_catch')}
    for i,x in sorted(v.items()):
        shot=t[i][0] if t[i] else {}
        k=i,shot.get('ms')
        events.append([g,i,x['ending'],x['run'],shot.get('ms'),offers.get(k,{}).get('partner'),
                       shot.get('arc'),shot.get('distance'),shot.get('belief'),touches.get(k,{}).get('first'),
                       shot.get('outcome','no-throw')])
    routes=get('before/'+g,'route')
    clocks=['/'.join(sorted({r['opens'] for r in routes if int(r['receiver'])==i})) for i in (0,1)]
    controls.append([g,*clocks,len(v),len(a),sum(x['outcome']=='target' for x in a),sum(int(r['run']) for r in v.values()),sum(int(r['sack']) for r in v.values()),mean(float(x['ep']) for x in v.values())])
emit('outdig','variant seed end run release_ms receiver arc distance belief first outcome',events)
emit('controls','variant out_ms dig_ms starts first_throws intended runs sacks ep',controls)
if not (root/'after').exists():sys.exit()
cards,bands,regress,pairs,starts=[],[],[],[],[]
for bank,label in [('before','H14'),('after','H15')]:
    for g in ['real','jog']:
        v,t=launches(bank+'/'+g)
        assert len(v)==288
        for i,x in sorted(v.items()):
            starts.append([label,g,i,x['card'],x['ending'],x['ep'],x['sack'],x['recorded_sack'],len(t[i]),t[i][0]['outcome'] if t[i] else 'no-throw'])
        for card in ['all','0','1','2','3']:
            keys=[i for i in v if card=='all' or v[i]['card']==card]
            a=[t[i][0] for i in keys if t[i]]
            p={i:float(v[i]['ep']) for i in keys}
            cards.append([label,g,card,len(p),len(a),sum(x['outcome']=='target' for x in a),sum(x['outcome']=='other' for x in a),sum(v[i]['ending']=='goal' for i in keys),sum(int(v[i]['sack']) for i in keys),mean(p.values())])
            if label=='H14': pairs.append([g,card,p])
            else:
                q=next(r for r in pairs if r[:2]==[g,card])
                q[2:]=diff(q[2],p)
        groups=defaultdict(list)
        for seq in t.values():
            for x in seq:
                for band in ['all','card'+x['card'],'decile'+str(min(9,int(float(x['belief'])*10)))]:
                    groups[band].append(x)
        for band,u in sorted(groups.items()):
            pred=mean(float(x['belief']) for x in u)
            real=mean(x['outcome']=='target' for x in u)
            bands.append([label,g,band,len(u),pred,real,pred-real])
    for g in ['cal','pl1','duo','tl','pair','t2','solo']:
        c=Counter(r['end'] for r in get(bank+'/'+g,'plays'))
        test='target' if g in ['cal','pl1','duo'] else 'goal' if g=='solo' else 'tackle'
        regress.append([label,g,c.total(),test,c[test],dict(c)])
emit('plays','build drill seed card ending ep sack recorded_sack throws first_result',starts)
emit('cards','build drill card starts throws intended other goals sacks ep',cards)
emit('value','drill card n H14 H15 delta low95 high95',pairs)
emit('calibration','build drill group throws belief caught error',bands)
emit('regressions','build drill starts metric count endings',regress)
