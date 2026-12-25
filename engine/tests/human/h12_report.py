"""Summarize frozen base and eval workflow artifacts by paired seed."""
import csv
import math
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import fmean, median, stdev

root, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
cards = ['slant-go', 'out-dig', 'curl-post', 'cross-over']
routes = ['slant', 'go', 'out', 'dig', 'post', 'curl', 'long-cross', 'short-cross']


def name(row):
    return routes[2*int(row['card']) + int(row.get('receiver',row.get('man')))]


def emit(file, rows):
    with (out/(file+'.csv')).open('w') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})


@lru_cache(None)
def read(build, bank, key):
    rows = []
    for file in sorted((root/build/bank).glob('*/'+key+'.csv')):
        with file.open() as f:
            rows.extend(csv.DictReader(f))
    return rows


def index(*args):
    rows = read(*args)
    items = {r['seed']:r for r in rows}
    assert len(rows)==len(items), args
    return items


def mean(a):
    return fmean(a) if a else None


def med(a):
    return median(a) if a else None


def ci(d):
    u = fmean(d)
    h = 1.96*stdev(d)/math.sqrt(len(d))
    return dict(delta=u,lo=u-h,hi=u+h)


def got(p):
    return p['end']=='target'


def hit(p):
    return p['end'] in ('target','other')


def summaries():
    counts, forecasts, reads, by_start, paired, regression = [],[],[],[],[],[]
    seeds = set(index('base','level-c','plays'))
    for build in ('base','eval'):
        for bank in ('lead-c','level-c','drop-c','real-a','real-c','jog-c','live-x'):
            play = index(build,bank,'plays')
            if not play:
                assert build=='eval' and bank=='lead-c'
                continue
            value = index(build,bank,'value')
            thrown = index(build,bank,'thrown')
            for band in ['all',*range(10)]:
                g = [k for k,r in thrown.items() if band=='all' or min(9,int(float(r['belief'])*10))==band]
                if not g:
                    continue
                b = fmean(float(thrown[k]['belief']) for k in g)
                y = sum(got(play[k]) for k in g)
                forecasts.append(dict(build=build,bank=bank,decile=band,n=len(g),believed=b,caught=y,
                                      actual=y/len(g),gap_pp=100*(b-y/len(g))))
            if not value:
                continue
            for group in ['all',*cards,'subset']:
                if group=='subset' and bank!='real-c' or bank=='jog-c' and group!='all':
                    continue
                ks = [k for k,v in value.items() if group=='all' or group=='subset' and k in seeds
                      or cards[int(v['card'])]==group]
                c = Counter(play[k]['end'] for k in ks)
                counts.append(dict(build=build,bank=bank,group=group,starts=len(ks),
                                   ep=fmean(float(value[k]['ep']) for k in ks),throws=sum(k in thrown for k in ks),
                                   **{x:sum(int(value[k][x]) for k in ks) for x in ['sack','run','turnover']},
                                   **{x:c[x] for x in ('target','other','loose','goal','tackle','ground','strip',
                                                       'intercept','boundary','out','drive_clock')}))
            if bank.startswith('real'):
                for k,v in value.items():
                    by_start.append(dict(build=build,arm=bank,**v,belief=thrown.get(k,{}).get('belief','')))
            if bank.endswith('-c'):
                data = read(build,bank,'progress')
                groups = dict(all=data,early=[r for r in data if r['index']=='0' and r['look']
                                             and 300<=int(r['ms'])<=1500])
                if bank=='real-c':
                    groups['fixed_subset'] = [r for r in groups['early'] if r['seed'] in seeds]
                    cutoff = {r['seed']:int(r['opening'])+1000 for r in read(build,bank,'timetable')
                              if int(r['man'])!=int(int(r['card'])>=2)}
                    groups['second_not_closed'] = [r for r in data if int(r['ms'])<cutoff[r['seed']]]
                    groups['active_look'] = [r for r in data if r['look']]
                for label,rows in groups.items():
                    n = sum(float(r['second_ep'])>-1e5 for r in rows)
                    reads.append(dict(build=build,bank=bank,sample=label,options=n,
                                      decisions=len(rows),share=n/len(rows) if rows else None))
    emit('outcomes',counts)
    emit('forecast',forecasts)
    emit('availability',reads)
    emit('starts',by_start)
    c = index('eval','real-c','value')
    assert len(c)==960
    for b,bank in [('eval','real-a'),('base','real-a'),('base','real-c')]:
        a = index(b,bank,'value')
        assert c.keys()==a.keys()
        for group in ['all',*cards]:
            ks = [k for k in c if group=='all' or cards[int(c[k]['card'])]==group]
            for metric in ['ep','target']:
                def stat(r):
                    return float(r['ep']) if metric=='ep' else r['ending']=='target'
                paired.append(dict(reference=b+'-'+bank,group=group,metric=metric,starts=len(ks),
                                   **ci([stat(c[k])-stat(a[k]) for k in ks])))
    emit('paired',paired)
    for bank,n in [('jog-c',480),('live-x',960),('single-x',288),('duo-x',288),('cal-x',960),
                   ('TL1-x',336),('TL2S-x',336),('T2-x',360),('solo-x',400)]:
        b, e = (index(x,bank,'plays') for x in ['base','eval'])
        assert len(e)==n and e.keys()==b.keys(),bank
        for label in (['tackle'] if bank.startswith('T') else ['goal'] if bank.startswith('solo') else ['target','team']):
            def stat(p):
                return hit(p) if label=='team' else p['end']==label
            regression.append(dict(bank=bank,metric=label,n=n,base=sum(map(stat,b.values())),
                                   eval=sum(map(stat,e.values())),changed_end=sum(e[k]['end']!=b[k]['end'] for k in e),
                                   **ci([stat(e[k])-stat(b[k]) for k in b])))
    emit('regression',regression)


def routes_report():
    motion, windows, shadow, timing = [],[],[],[]
    schedule = read('eval','real-c','timetable')
    for route in routes:
        t = next(r for r in schedule if name(r)==route)
        timing.append(dict(route=route,**t))
    emit('schedule',timing)
    emit('shoulder',read('eval','real-c','over_shoulder')[:4])
    for build,bank in [('base','real-c'),('eval','real-c'),('eval','real-d'),('eval','real-g')]:
        data = read(build,bank,'windows')
        measured = read(build,bank,'route')
        for route in routes+['all']:
            subset = [r for r in data if route=='all' or name(r)==route]
            opened = [r for r in subset if int(r['open'])]
            unchanged = [r for r in opened if not int(r['changed'])]
            clean = [r for r in unchanged if not int(r['avoided']) and not int(r['impeded'])]
            on = sum(float(r['nearest'])<=1 and abs(float(r['delta']))<=.3 for r in clean)
            windows.append(dict(build=build,bank=bank,route=route,n=len(subset),opened=len(opened),
                                unchanged=len(unchanged),clean=len(clean),on_time=on,
                                fraction=on/len(clean) if clean else None,seen=sum(int(r['seen']) for r in clean),
                                median_m=med([float(r['nearest']) for r in clean]),
                                abs_s=med([abs(float(r['delta'])) for r in clean])))
            if route=='all':
                continue
            plays = index(build,bank,'plays')
            g = [r for r in measured if name(r)==route]
            brake = [r for r in g if int(r['drive'])>=0]
            held = [r for r in g if int(r['held']) and hit(plays[r['seed']])]
            look = [r for r in held if int(r['look'])>=0]
            motion.append(dict(build=build,bank=bank,route=route,n=len(g),brake_n=len(brake),
                               brake_s=med([(int(r['drive'])-int(r['brake']))/1000 for r in brake]),
                               slow_mps=med([float(r['min_speed']) for r in brake]),
                               peak_mps=med([float(r['max_speed']) for r in g]),
                               catches=len(held),look_n=len(look),
                               head_to_catch_s=med([(int(r['end'])-int(r['look']))/1000 for r in look])))
    emit('motion',motion)
    emit('windows',windows)
    d,e = (index('eval','real-'+arm,'shadows') for arm in 'de')
    assert d.keys()==e.keys() and len(d)==240
    for k,r in d.items():
        i = 1 if int(r['card'])<2 else 0
        def gap(j):
            return math.hypot(*(float(r[a+str(j)])-float(e[k][a+str(j)]) for a in 'xy'))
        shadow.append(dict(seed=k,card=cards[int(r['card'])],with_ms=r['ms'],without_ms=e[k]['ms'],
                           with_m=float(r['path'+str(i)]),without_m=float(e[k]['path'+str(i)]),
                           shift_m=gap(i),other_shift_m=gap(1-i)))
    emit('decoy',shadow)
    emit('boundary',[dict(build=b,bank=bank.name,
           twins=sum(int(f.read_text().split()[1]) for f in bank.glob('*/log')))
           for b in ['base','eval'] for bank in sorted((root/b).iterdir()) if bank.is_dir()])


if __name__=='__main__':
    summaries()
    routes_report()
    phases, bands, work, decoys = [], [], [], []
    for bank in ('real-c','jog-c','live-x'):
        logs = index('eval',bank,'training')
        attempts = {r['seed'] for r in read('eval',bank,'responses') if int(r['attempt'])}
        first = index('eval',bank,'live_catch')
        plays = index('eval',bank,'plays')
        for k,q in index('eval',bank,'thrown').items():
            p=logs[k]
            hand=first[k]['first']==p['partner']+'_hand'
            phases.append(dict(bank=bank,seed=k,decile=min(9,int(10*float(q['belief']))),
                               belief=float(q['belief']),tried=int(hand or k in attempts),
                               hand=int(hand),caught=int(got(plays[k])),first=first[k]['first'],
                               **{t:float(p[t]) for t in ('scheduled','receipt','opportunity','grip','bend','motion_gap','mark')}))
        for i in range(10):
            r = [z for z in phases if z['bank']==bank and z['decile']==i]
            if r:
                bands.append(dict(bank=bank,decile=i,n=len(r),
                     **{t:mean([z[t] for z in r]) for t in ('belief','tried','hand','caught','scheduled','receipt',
                                                          'opportunity','grip','bend','motion_gap','mark')}))
    emit('events',phases)
    emit('diagnosis',bands)
    with (out/'decoy.csv').open() as f:
        shifts = list(csv.DictReader(f))
    for label in ['all',*cards]:
        g = [r for r in shifts if (label=='all' or label==r['card']) and r['with_ms']==r['without_ms']=='5000']
        decoys.append(dict(card=label,pairs=len(g),**{k:mean([float(r[k]) for r in g])
            for k in ('with_m','without_m','shift_m','other_shift_m')},
            **ci([float(r['with_m'])-float(r['without_m']) for r in g])))
    emit('decoy_means',decoys)
    for arm in ['a','c']:
        v=index('eval','real-'+arm,'value')
        for end in sorted(set(r['ending'] for r in v.values())):
            eps=[float(r['ep']) for r in v.values() if r['ending']==end]
            work.append(dict(arm=arm,end=end,n=len(eps),mean=mean(eps),contribution=sum(eps)/len(v)))
    emit('contributions',work)
    if (root/'speed').exists():
        times=[]
        for f in sorted((root/'speed').glob('*.csv')):
            build,fixture,trial=f.stem.split('-')
            with f.open() as fp:
                times.append(dict(build=build,fixture=fixture,trial=trial,**next(csv.DictReader(fp))))
        emit('cpu',times)
    # Outcome changes outside the main effect, and the split between
    # earning a different endpoint and reaching the same one elsewhere.
    attribution = []
    for ref,control,policy,arm in [('base','real-a','eval','real-a'),('eval','real-a','eval','real-c'),
                                    ('base','real-c','eval','real-c')]:
        a=index(ref,control,'value')
        c=index(policy,arm,'value')
        pairs=Counter((a[k]['ending'],c[k]['ending']) for k in a)
        for left,right in sorted(pairs):
            diff=[float(c[k]['ep'])-float(a[k]['ep']) for k in a
                  if (a[k]['ending'],c[k]['ending'])==(left,right)]
            attribution.append(dict(before=ref+'-'+control,after=policy+'-'+arm,
                                from_end=left,to_end=right,n=len(diff),delta_per_start=sum(diff)/len(a)))
    emit('transitions',attribution)
    raw=[]
    for tag in ('real-c','real-d','real-g'):
        w={(r['seed'],r['receiver']):r for r in read('eval',tag,'windows')}
        for r in read('eval',tag,'route'):
            q=w[r['seed'],r['receiver']]
            raw.append(dict(bank=tag,route=name(r),**(q|r)))
    emit('runners',raw)
    # Historical open controls can retain assignments from the formation.
    # Only multiple-outlet scenes use the new fit.
    firsts = []
    for build in ('base','eval'):
        for bank in ['real-a','real-c','drop-c','level-c']:
            label = index(build,bank,'value')
            shots = index(build,bank,'training')
            for card,name_ in enumerate(cards):
                for r in (0,1):
                    receiver = 'A:02' if r else 'A:00'
                    take = [k for k,v in label.items() if int(v['card'])==card and
                            k in shots and shots[k]['partner']==receiver]
                    firsts.append(dict(build=build,bank=bank,card=name_,route=routes[2*card+r],
                            rank=1+int(r!=int(card>=2)),targets=len(take),
                            secured=sum(label[k]['ending']=='target' for k in take)))
    emit('targets',firsts)
    if (root/'first').is_dir():
        d=index('eval','real-d','shadows')
        e=index('','first','shadows')
        assert len(e)==240 and d.keys()==e.keys()
        extras=[]
        for k,r in d.items():
            j=int(int(r['card'])>=2)
            assert r['ms']==e[k]['ms']=='5000'
            extras.append(dict(seed=k,route=routes[2*int(r['card'])+j],
                    with_m=float(r['path'+str(j)]),without_m=float(e[k]['path'+str(j)]),
                    shift_m=math.hypot(*(float(r[a+str(j)])-float(e[k][a+str(j)]) for a in 'xy'))))
        emit('first_decoy',extras)
        result=[]
        for route in ['slant','out','curl','short-cross','untargeted']:
            g=[q for q in extras if q['route']==route or
               (route=='untargeted' and q['route'] in ('curl','short-cross'))]
            result.append(dict(route=route,n=len(g),**{k:mean([v[k] for v in g])
                for k in ('with_m','without_m','shift_m')},**ci([z['with_m']-z['without_m'] for z in g])))
        emit('first_decoy_means',result)
