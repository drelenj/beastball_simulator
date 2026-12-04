"""CRN-relative returns, game-fold shrinkage selection and held-out decision gauge."""
import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import mean, median, stdev
from time import process_time
from types import SimpleNamespace

from native.blitz_archery import choose_groups
from native.drill2_values import SCHEMA
from native.prism_core import Menu, Option
from .actions import crn_seed
from .grade import continuation_table, load_mines
from .mine import BOOK_SHA, write_json
from .report import render

GRID = (5,10,20,40,80,160)
LEVELS = (.40,.70,1.)


def summary(values):
    return dict(n=len(values),mean=mean(values),se=stdev(values)/sqrt(len(values)) if len(values)>1 else None)


def relative(row):
    options=row['options']
    archer=row['stage']=='archery'
    returns=[[s['net']+s['continuation'] for s in o['samples']] for o in options]
    hold=next((i for i,o in enumerate(options) if o['kind']=='archer_hold'),None)
    ref=returns[hold] if archer else list(map(mean,zip(*returns,strict=True)))
    hand_ref=0. if archer else mean(o['hand'] for o in options)
    for o,draws in zip(options,returns,strict=True):
        delta=[a-b for a,b in zip(draws,ref,strict=True)]
        o.update(r=mean(delta),h=o['hand']-hand_ref,se=stdev(delta)/sqrt(len(delta)),q=mean(draws))
    return row


def informative(moments):
    return [o for m in moments for o in m['options'] if o['cell'] is not None]


def fit_stage(moments,k=None,*,fixed_scale=None,equal_moments=False):
    rows=informative(moments)
    if not rows: raise ValueError('empty fitting stage')
    if equal_moments:
        # The Archer hold is a fixed zero row. It has its share of the
        # moment's unit weight and contributes zero to the normal equations.
        w = [1 / len(m['options']) for m in moments for o in m['options'] if o['cell'] is not None]
        default = None
    else:
        positive = [o['se'] for o in rows if o['se'] > 0]
        default = median(positive) if positive else 1.
        w = [1 / (o['se'] or default)**2 for o in rows]
    regularizer=(k or 0)*median(w)
    cells=defaultdict(lambda:[0.,0.,0.,0])
    hh=hr=0.
    for o,weight in zip(rows,w):
        h,r=o['h'],o['r']
        hh+=weight*h*h
        hr+=weight*h*r
        sums=cells[o['cell']]
        sums[0]+=weight
        sums[1]+=weight*h
        sums[2]+=weight*r
        sums[3]+=1
    if k is not None:
        for total,sh,sr,_ in cells.values():
            hh-=sh*sh/(total+regularizer)
            hr-=sh*sr/(total+regularizer)
    scale=hr/hh if hh>0 else 1.
    if fixed_scale is not None:
        scale = fixed_scale
    table={}
    if k is not None:
        for key,(total,sh,sr,n) in sorted(cells.items()):
            resid=sr-scale*sh
            table[key]=dict(n=n,mean_resid=resid/total,correction=resid/(total+regularizer))
    return dict(scale=scale,cells=table,k=k,zero_se=sum(o['se']==0 for o in rows),
                fallback_se=default)


def prediction(model,o):
    return model['scale']*o['h']+model['cells'].get(o['cell'],{}).get('correction',0.) if o['cell'] else 0.


def mse(m,model,*,equal_moments=False):
    return mean((o['r']-prediction(model,o))**2 for o in m['options'] if equal_moments or o['cell'])


def train(train_data,test_data,pilot,*,equal_moments=False):
    scores = {'unit': {}, 'fitted': {}}
    for mode, curve in scores.items():
        for k in GRID:
            losses = []
            for fold in range(4):
                left = [m for m in train_data if (m['seed']-2001)%4 != fold]
                right = [m for m in train_data if (m['seed']-2001)%4 == fold]
                if pilot:
                    left, right = train_data, train_data
                if not left or not right:
                    continue
                model = fit_stage(left, k, fixed_scale=1. if mode=='unit' else None,
                                  equal_moments=equal_moments)
                losses.extend(mse(m,model,equal_moments=equal_moments) for m in right)
                if pilot:
                    break
            curve[k] = mean(losses)
    picks = {mode:min(GRID,key=lambda k:(curve[k],-k)) for mode,curve in scores.items()}
    errors = {mode:scores[mode][k] for mode,k in picks.items()}
    # A single game cannot justify changing the slope. With no relative
    # return signal, a zero slope wins trivially by suppressing all values.
    signal = any(o['r'] != 0. for o in informative(train_data))
    mode = 'fitted' if not pilot and signal and errors['fitted'] < errors['unit'] else 'unit'
    full = fit_stage(train_data,picks[mode],fixed_scale=1. if mode=='unit' else None,
                     equal_moments=equal_moments)
    baseline = fit_stage(train_data,equal_moments=equal_moments)
    hand=[mse(m,baseline,equal_moments=equal_moments) for m in test_data]
    learned=[mse(m,full,equal_moments=equal_moments) for m in test_data]
    metrics=dict(hand_scale=baseline['scale'],cv=scores,scale_errors=errors,scale_choice=mode,scale_signal=signal,hand_mse=summary(hand),
                 corrected_mse=summary(learned),delta=summary([b-a for a,b in zip(hand,learned)]))
    return full,metrics


def choice(moment,model,level,draw):
    view=SimpleNamespace(registry_ratings=[(r,level) for r in
                         ('playmaking','archery','disruption','suppression')],
                         core_entropy=f"drill2/gauge/{moment['moment']}/{draw}")
    menu=Menu(view)
    options=[]
    for o in moment['options']:
        value=o['hand'] if model is None else (model['scale']*o['hand']+
              model['cells'].get(o['cell'],{}).get('correction',0.) if o['cell'] else 0.)
        options.append(Option(o['index'],value-o['price']*o['cost'],o['owner'],o['label']))
    if moment['stage']=='carrier':
        return menu.choose('carrier',options).intent
    return choose_groups(menu,[o for o in options if o.owner!='archery'],
                         [o for o in options if o.owner=='archery']).intent


def gauge(moments,model):
    results={}
    shares=defaultdict(Counter)
    for flavor,values in [('hand',None),('D2',model)]:
        for rating in LEVELS:
            regrets=[]
            for m in moments:
                by_id={o['index']:o for o in m['options']}
                best=max(o['q'] for o in by_id.values())
                chosen=[by_id[choice(m,values,rating,draw)] for draw in range(20)]
                regrets.append(mean(best-o['q'] for o in chosen))
                if rating==.7:
                    for o in chosen:
                        kind = (o['cell'] or 'hold').split('/')[0]
                        if kind=='carry' and o['label'].startswith('shoot:'):
                            kind='shoot-release-carry'
                        shares[flavor][kind]+=1
            results[flavor,rating]=regrets
    def diff(a,b):
        return summary([x-y for x,y in zip(results[a],results[b],strict=True)])
    return dict(regret={f'{f}/{r}':summary(v) for (f,r),v in results.items()},
                high_minus_low=diff(('D2',1.),('D2',.4)),D2_minus_hand_070=diff(('D2',.7),('hand',.7)),
                choice_share={f:{kind:n/count.total() for kind,n in count.items()} for f,count in shares.items()})


def check_grade(row, moment):
    if any(row[k] != moment[k] for k in ('moment','rank','seed','stage','group','cut')):
        raise ValueError('grade does not match its mined moment')
    if len(row['options']) != len(moment['options']):
        raise ValueError('incomplete graded menu')
    for observed, original in zip(row['options'], moment['options'], strict=True):
        if {k:v for k,v in observed.items() if k not in ('samples','emitted')} != original:
            raise ValueError('graded option differs from mining manifest')
        samples = observed['samples']
        if len(samples)!=24 or any(s['index']!=i or s['seed']!=crn_seed(row['moment'],i)
                                   for i,s in enumerate(samples)):
            raise ValueError('incomplete or unpaired replicates')


def archer_evidence(moments):
    groups = defaultdict(list)
    options = []
    for moment in moments:
        if moment['stage'] != 'archery':
            continue
        for option in moment['options']:
            if not option['cost']:
                continue
            fields = ('released', 'hit', 'froze')
            rates = {key:mean(s[key] for s in option['samples']) for key in fields}
            groups[moment['group']].append((moment['rank'], rates, len(option['samples'])))
            options.append(dict(moment=moment['moment'], option=option['label'], **rates,
                                paired_return=option['r'], se=option['se']))
    pooled = {}
    for group, rows in groups.items():
        by_moment = defaultdict(list)
        for rank, rates, n in rows:
            by_moment[rank].append(rates)
        pooled[group] = dict(rollouts=sum(n for _,_,n in rows),
                             **{k:summary([mean(r[k] for r in values)
                                           for values in by_moment.values()]) for k in fields})
    return dict(groups=pooled,options=options)


def fit(directory, grades, out, pilot=False):
    start=process_time()
    mines=load_mines(directory)
    mined = {m['rank']:m for g in mines for m in g['moments']}
    moments = []
    fingerprints = sha256()
    for path in sorted(grades.glob('*.json.gz')):
        payload = path.read_bytes()
        fingerprints.update(path.name.encode() + sha256(payload).digest())
        row = json.loads(gzip.decompress(payload))
        check_grade(row, mined[row['rank']])
        moments.append(relative(row))
    expected={m['rank'] for g in mines for m in g['moments']}
    if pilot:
        if len(moments)!=6 or {m['seed'] for m in moments}!={2001}: raise ValueError('incomplete pilot')
    elif ({g['seed'] for g in mines}!=set(range(2001,2041)) or expected!={m['rank'] for m in moments}):
        raise ValueError('incomplete production inputs')
    model=dict(schema=SCHEMA,stages={},source=dict(
        workbook_sha256=BOOK_SHA, grade_set_sha256=fingerprints.hexdigest(), config='FINAL2',
        pilot=pilot, train_seeds=sorted(g['seed'] for g in mines if g['seed']<=2032),
        holdout_seeds=sorted(g['seed'] for g in mines if g['seed']>=2033)))
    report=dict(pilot_in_sample=pilot,continuation=continuation_table(mines),stages={},
                seed_counts={g['seed']: dict(Counter(m['group'] for m in g['moments'])) for g in mines})
    for stage in ('carrier','archery'):
        train_data=[m for m in moments if m['stage']==stage and m['seed']<=2032]
        test_data=train_data if pilot else [m for m in moments if m['stage']==stage and m['seed']>=2033]
        fitted,metrics=train(train_data,test_data,pilot)
        model['stages'][stage]=fitted
        report['stages'][stage]=dict(metrics,train=len(train_data),holdout=len(test_data),gauge=gauge(test_data,fitted))
        if stage=='archery':
            prices=[]
            for m in train_data:
                best=max((o for o in m['options'] if o['cost']),key=lambda o:(o['r'],-o['index']))
                prices.append(max(0.,best['r'])/best['cost'])
            report['v_ref']=summary(prices)
            model['v_ref']=mean(prices)
    report['archer'] = archer_evidence([m for m in moments if pilot or m['seed']>=2033])
    times=[json.loads(p.read_text()) for p in grades.glob('*.time.json')]
    report['timing']={}
    for stage in ('carrier','archery'):
        timed=[r for r in times if r['stage']==stage]
        count=sum(r['rollouts'] for r in timed)
        cpu=sum(r['cpu_s'] for r in timed)
        report['timing'][stage]=dict(rollouts=count,cpu_s=cpu,cpu_s_per_rollout=cpu/count)
    report['timing']['mine_cpu_s']=sum(g['cpu_s']+g['capture_cpu_s'] for g in mines)
    report['timing']['fit_gauge_cpu_s']=process_time()-start
    out.mkdir(exist_ok=True, parents=True)
    write_json(out/'drill-v2.json',model)
    write_json(out/'results.json',report)
    (out/'RESULTS.md').write_text(render(report,model))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('directory','grades','out'): p.add_argument(name,type=Path)
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    fit(a.directory,a.grades,a.out,a.pilot)
