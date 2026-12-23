"""CX-H6 observer. Reads finished trials only. No match inputs or fitting."""
from collections import Counter
import csv
import gzip
from math import sqrt
from pathlib import Path
from statistics import mean, median, stdev
import sys

base, current, output = map(Path,sys.argv[1:])
output.mkdir(parents=True,exist_ok=True)


def read(root, drill, name):
    with (root/drill/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (output/(name+'.csv')).open('w',newline='') as raw:
        w=csv.DictWriter(raw, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def changes(one,two):
    assert len(one)==len(two)
    for a,b in zip(one,two):
        assert (a['seed'],a['dx'],a['dy'])==(b['seed'],b['dx'],b['dy'])
        yield int(b['end']=='tackle')-int(a['end']=='tackle')


def metrics(build, label, rows):
    def num(k):
        return sum(int(x[k]) for x in rows)
    def avg(k):
        return round(mean(float(x[k]) for x in rows),4)
    n=len(rows)
    ends=Counter(x['end'] for x in rows)
    both=sum(x['credit0']==x['credit1']=='1' for x in rows)
    assert num('credit0')+num('credit1')-both==ends['tackle']
    times=[float(x['contact_ms']) for x in rows if float(x['contact_ms'])>=0]
    return dict(build=build,cell=label,n=n,tackles=ends['tackle'],goals=ends['goal'],
                side=sum(x['exit_line']=='side' for x in rows),
                end_line=sum(x['exit_line']=='end' for x in rows),exits=ends['boundary'],ground=ends['ground'],strips=ends['strip'],
                clock=ends['drive_clock'],d1=num('credit0'),d2=num('credit1'),
                d1_pct=round(100*num('credit0')/n,3),d2_pct=round(100*num('credit1')/n,3),
                d2_after_miss=num('second_after_miss'),
                d2_no_prior_miss=num('credit1')-num('second_after_miss'),
                joint_credit=both,tackle_both_held=num('shared_hold'),
                metres=avg('gain_m'),forward_mps=avg('forward_mps'),
                first_contact_n=len(times),mean_ms=round(mean(times),1),
                back=num('back'),back_or_out=sum(x['back']=='1' or x['out']=='1' for x in rows),
                collision_plays=num('collision'),collision_plays_per100=round(num('collision')*100/n,3),
                impulse_runs=num('collision_episodes'),both_commit_500ms=num('together'),
                both_commit_pct=round(num('together')*100/n,3),
                overlap=num('overlap'),overlap_pct=round(num('overlap')*100/n,3))


summaries, effects, trials, reg = [],[],[],[]
for build, root in [('H5',base),('H6',current)]:
    cells={}
    for drill in ['dodge','TL1','TL2S','TL2']:
        rows=read(root,drill,'pair')
        plays=read(root,drill,'plays')
        assert len(rows)==len(plays)==(1200 if drill=='dodge' else 336)
        if drill.startswith('TL'):
            cases=read(root,drill,'cases')
            assert len(cases)==len(rows)
            for x,c in zip(rows,cases):
                # Historical observer prior to TL2S kept the TL gap in cases.
                assert float(x['dx']) in (0,float(c['metres']))
                x['dx']=c['metres']
        calls=read(root,drill,'drill')
        for x,p,d in zip(rows,plays,calls,strict=True):
            assert x['seed']==d['seed']
            x['overlap']=d['duplicate']
            x['exit_line']=''
            if p['end']=='boundary':
                x['exit_line']='side' if not 0<=float(p['y'])<=70 else 'end'
            assert (x['seed'],x['end'])==(p['seed'],p['end'])
            trials.append(dict(build=build,**x,x=p['x'],y=p['y']))
        if drill=='dodge':
            for w in ['0.5','1','2']:
                for n in ['1','2']:
                    cells[w+'/'+n]=[r for r in rows if r['n']==n and r['w']==w]
        else:
            cells[drill]=rows
    assert Counter(float(r['y2']) for r in cells['TL2S'])=={0:168,10:84,-10:84}
    for name,rows in cells.items():
        summaries.append(metrics(build,name,rows))
    for name in ['0.5','1','2','live']:
        a,b=(cells['TL1'],cells['TL2S']) if name=='live' else (cells[name+'/1'],cells[name+'/2'])
        ds=list(changes(a,b))
        delta=100*mean(ds)
        half=100*1.96*stdev(ds)/sqrt(len(a))
        dm=mean(float(y['gain_m'])-float(x['gain_m']) for x,y in zip(a,b))
        effects.append(dict(build=build,cell=name,n=len(a),plus=ds.count(1),minus=ds.count(-1),
                            pp=round(delta,3),lo95=round(delta-half,3),hi95=round(delta+half,3),
                            metres=round(dm,4),rate_gate=delta>half,gain_gate=dm<0))
    for drill,success,n in [('TL1','tackle',336),('TL2','tackle',336),('TL2S','tackle',336),
                            ('T2','tackle',360),('PL1','target',960),('solo','goal',400)]:
        p=read(root,drill,'plays')
        assert len(p)==n and len({x['seed'] for x in p})==n
        ends=Counter(x['end'] for x in p)
        assert not ends.keys()-set('tackle goal boundary ground strip drive_clock target loose other'.split())
        side=sum(x['end']=='boundary' and not 0<=float(x['y'])<=70 for x in p)
        initial=read(base,drill,'plays')
        assert all(x['seed']==y['seed'] for x,y in zip(p,initial))
        reg.append(dict(build=build,drill=drill,n=n,success=success,rate_pct=round(100*ends[success]/n,3),
                        changed_play_rows=sum(x!=y for x,y in zip(p,initial)),
                        tackle=ends['tackle'],goal=ends['goal'],side=side,end_line=ends['boundary']-side,
                        ground=ends['ground'],strip=ends['strip'],clock=ends['drive_clock'],
                        target=ends['target'],loose=ends['loose'],other=ends['other']))
save('cells',summaries)
save('paired',effects)
save('regression',reg)
with gzip.open(output/'trials.csv.gz','wt',newline='') as f:
    w=csv.DictWriter(f,list(trials[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(trials)
arm=Counter(x['spare_arm'] for x in cells['TL1'])
print(arm)
save('holds',read(current,'TL1','arms'))
if (current.parent/'perf').exists():
    trials=[]
    for name,b in [('H5','v0'),('H6','b')]:
        for mode in ['base','front']:
            for i in range(1,4):
                csvfile=current.parent/'perf'/f'{b}-{mode}-{i}.csv'
                with csvfile.open() as f:
                    trials.append(dict(build=name,mode=mode,trial=i,**next(csv.DictReader(f))))
    save('cpu',trials)
