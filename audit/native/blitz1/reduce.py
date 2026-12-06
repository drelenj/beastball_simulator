"""Produce review tables offline. Game is the paired sampling unit. Never impute a missing game."""
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path
from statistics import mean, median, stdev
import argparse
import gzip
import json

from audit.native.soak.summary import boundary_counts, BOUNDARY_KEEP_METRIC
from .archive import games
from .run import HERE
from .verification import summary_tables

D1_IDS=[f'r{i:03d}-s{s}' for i in range(4) for s in (1,2)]
KEYS=('possessions','interceptions',BOUNDARY_KEEP_METRIC,'clock','attempt_share','strong_margin')


def average(xs):
    xs=list(xs)
    return mean(xs) if xs else None


def percent(a,b):
    return 100*a/b if b else None


def se(xs):
    return stdev(xs)/sqrt(len(xs)) if len(xs)>1 else None


def fmt(x):
    return '—' if x is None else f'{x:.2f}'


def paired(xs):
    return f'{fmt(average(xs))} ± {fmt(se(xs))}' if xs else 'NOT RUN'


def keeper(r):
    box=r['box']['teams']
    k=r['diagnosis']['keepers']
    h=[x for x in r['keeper'] if 'reachable' in x]
    shots=r.get('rb336',{}).get('shots',[])
    bs=r.get('blitz',{}).get('shots',[])
    shot_count=k['total']['faced']
    moving=(sum(x['speed']>x['threshold'] for x in shots) if shots else
            sum(x['speed']>x['set_speed'] for x in bs) if bs else r['unset'])
    witnessed=(len(shots) if shots else len(bs) if bs else shot_count)
    return dict(box_saves=sum(x['saves'] for x in box),box_faced=sum(x['shots_faced'] for x in box),
            event_saves=k['total']['saves'],event_faced=shot_count,on_target=k['total']['on_target'],
            reachable=sum(x['reachable'] for x in h),projected=len(h),moving=moving,motion_n=witnessed,
            bands=[k['by_band'].get(str(b),{}).get('faced',0) for b in (2,3,4)],
            clock=sum(x['turnovers_by_type'].get('play_clock',0) for x in box))


def metrics(r,g):
    box=r['box']['teams']
    sumkey=lambda k:sum(x[k] for x in box)
    losses=Counter()
    methods=Counter()
    for x in box:
        losses.update(x['turnovers_by_type'])
        methods.update(x['scoring_points_by_method'])
    side=g.get('stronger','A')
    margin=r['score'][side]-r['score']['B' if side=='A' else 'A']
    raw=r.get('blitz',{})
    costs=[e for e in raw.get('budget',[]) if e['event']=='blitz_freeze_charge']
    boundary_split = {key:n/2 for key,n in boundary_counts(r['box']['possessions']).items()}
    return dict(**boundary_split,possessions=sumkey('possessions')/2,points=sumkey('points')/2,
            interceptions=losses['interception']/2,boundary=losses['out_of_bounds']/2,clock=losses['play_clock']/2,
            attempt_share=percent(sumkey('possessions_ending_in_attempt'),sumkey('possessions')),
            strong_margin=margin,within_5=100*(abs(margin)<=5),keeper_box=percent(sumkey('saves'),sumkey('shots_faced')),
            arrows=sumkey('arrows_fired')/2,freezes=sumkey('freezes')/2,illegal_arrows=sumkey('illegal_arrows')/2,
            stretch_starts=r['events'].get('stretch_start',0),stretch_goals=r['events'].get('stretch_goal',0),
            cpu_s=r['cpu_s'], **{f'scoring_{k}':v/2 for k,v in methods.items()},
            **{f'loss_{k}':v/2 for k,v in losses.items()},
            **({'freeze_points':sum(e['data']['cost'] for e in costs)/2,
                'carrier_freezes':sum(e['data']['carrier'] for e in costs)/2,
                'noncarrier_freezes':sum(not e['data']['carrier'] for e in costs)/2,
                'inert_hits':r['events'].get('blitz_arrow_inert',0)/2} if costs else {}))


def render():
    schedule={r['id']:r for r in json.loads((HERE/'schedule.json').read_text())}
    rows={}
    for path in sorted((HERE/'raw').glob('*.json.gz')):
        r=json.loads(gzip.decompress(path.read_bytes()))
        if r['status']!='final' or r['invariants']!='passed':
            raise ValueError(path)
        rows[r['arm'],r.get('game_id',r.get('id'))]=r
    hist={arm:list(games(arm)) for arm in ('A6','E1')}
    for arm,items in hist.items():
        for r in items:
            rows.setdefault((arm,r['game_id']),r)
    out=['# BLITZ-1 measured tables','',
         'Historical evidence uses the pinned Git objects in `archive.py`. Rates pool counts. Paired uncertainties use independent games.',
         '', '## D1 matched Keeper ladder','',
         '| Build | Games | Box saves/faced | Box % | Event saves/faced | Event % | Shots faced <10 / 10–20 / 20+ | Reachable / projected on target | Above set threshold / observed releases | Clock turnovers/team |',
         '|---|---:|---|---:|---|---:|---|---|---|---:|']
    common=[i for i in D1_IDS if all((arm,i) in rows for arm in ('A6','B4','R3','E1'))]
    for arm in ('A6','B4','R3','E1'):
        data=[keeper(rows[arm,i]) for i in common]
        if not data:
            continue
        total=lambda k:sum(v[k] for v in data)
        ratio=lambda a,b:f'{total(a)}/{total(b)}'
        bands=' / '.join(str(sum(v['bands'][j] for v in data)) for j in range(3))
        out.append(f"| {arm} | {len(data)} | {ratio('box_saves','box_faced')} | {fmt(percent(total('box_saves'),total('box_faced')))} | {ratio('event_saves','event_faced')} | {fmt(percent(total('event_saves'),total('event_faced')))} | {bands} | {ratio('reachable','projected')} | {ratio('moving','motion_n')} | {fmt(total('clock')/(2*len(data)))} |")
    out += ['', 'Included game IDs: '+', '.join(common)+'.',
            'Box saves use ledger credits; event saves use the shot-flight witness. The envelope denominator includes on-target flights with sufficient trajectory data. Set thresholds follow each build.',
            '', '## Clock and stretch','',
            '| Build | Games with event observers | Expiries by tackle count | Last snap to expiry, median s | Mean witnessed carrier speed in last 5 s, m/s | Edge intervention in last 5 s | Stretch starts | Outcomes | Median start distance / speed / defender distance |',
            '|---|---:|---|---:|---:|---:|---:|---|---|']
    for arm in ('B4','R3','E1','FINAL'):
        data=[r['blitz'] for (k,_),r in rows.items() if arm==k and 'blitz' in r]
        clocks=[x for w in data for x in w['expiries']]
        stretches=[x for w in data for x in w['stretches']]
        cd=Counter(x['tackle'] for x in clocks)
        outcomes=Counter(x['outcome'] for x in stretches)
        intervals=[x['since_scrimmage_ms']/1000 for x in clocks if x['since_scrimmage_ms'] is not None]
        speeds=[average(s[2] for s in x['speeds'] if s[2] is not None) for x in clocks]
        triple=' / '.join(fmt(median([x[k] for x in stretches if x[k] is not None])) if stretches else '—' for k in ('distance','speed','defender'))
        out.append(f"| {arm} | {len(data)} | {dict(sorted(cd.items()))} | {fmt(median(intervals) if intervals else None)} | {fmt(average(v for v in speeds if v is not None))} | {sum(x['edge_last_5s'] for x in clocks)}/{len(clocks)} | {len(stretches)} | {dict(sorted(outcomes.items()))} | {triple} |")
    e=hist['E1']
    clock=sum(keeper(r)['clock'] for r in e)
    starts=sum(r['events'].get('stretch_start',0) for r in e)
    goals=sum(r['events'].get('stretch_goal',0) for r in e)
    out+=['', f'The {len(e)} archived E1 games contain {clock} ledger play-clock turnovers, {starts} stretch starts and {goals} stretch goals. Historical records omit individual expiry motion and stretch start state. Observer samples above are identified separately.',
          '', '## D4 stronger-team intervention','',
          '| Wide DEV game | E1 margin | G1 physical | G2 technique | G3 information | G4 decisions | G5 specialists | GA all |',
          '|---|---:|---:|---:|---:|---:|---:|---:|']
    for gid,g in schedule.items():
        if g['split']!='dev' or g['band']!='wide':continue
        original=rows.get(('E1',gid))
        ref=metrics(original,g)['strong_margin'] if original else None
        values=[]
        for arm in ('G1','G2','G3','G4','G5','GA'):
            alt=rows.get((arm,gid))
            m=metrics(alt,g)['strong_margin'] if alt else None
            values.append(f'{m} ({m-ref:+})' if m is not None and ref is not None else 'NOT RUN')
        out.append(f"| {gid} | {ref if ref is not None else 'NOT RUN'} | "+' | '.join(values)+' |')
    out+=['','## Paired trials and verification','',
          '| Arm | Set | Paired games | Δ possessions/team | Δ INT/team | Δ boundary after pass/team | Δ clock/team | Δ attempts, pp | Δ stronger margin (medium/wide) | Δ points/team |',
          '|---|---|---:|---|---|---|---|---|---|']
    from .decisions import evaluate
    _, decisions=evaluate(rows,schedule)
    plan=[(r['arm'],r['reference'],'dev') for r in decisions]
    plan.extend([('FINAL','E1','dev'),('FINAL','E1','holdout')])
    for arm,ref,split in plan:
        paired_rows=[(g,metrics(rows[ref,gid],g),metrics(rows[arm,gid],g)) for gid,g in schedule.items()
                     if g['split']==split and (ref,gid) in rows and (arm,gid) in rows]
        diffs=[paired([b[key]-a[key] for g,a,b in paired_rows if key!='strong_margin' or g['band']!='tight']) for key in (*KEYS,'points')]
        out.append(f'| {arm} − {ref} | {split} | {len(paired_rows)} | '+' | '.join(diffs)+' |')
    out+=['','## Keep/revert decision','',
          '| Candidate | Reference | Complete pairs | Decision |','|---|---|---:|---|']
    for d in decisions:
        out.append(f"| {d['candidate']} | {d['reference']} | {d['completed']}/12 | {d['decision']} |")
    for decision in decisions:
        cname=decision['candidate']
        if cname=='C4':
            matches=[(metrics(rows[decision['reference'],gid],g),metrics(rows[decision['arm'],gid],g))
                     for gid,g in schedule.items() if g['split']=='dev' and
                     (decision['reference'],gid) in rows and (decision['arm'],gid) in rows]
            if matches:
                out+=['','| C4 common DEV set | Games | Stretch goals | Starts | Goals per start |',
                      '|---|---:|---:|---:|---:|']
                for col,label in enumerate((decision['reference'],decision['arm'])):
                    starts=sum(pair[col]['stretch_starts'] for pair in matches)
                    won=sum(pair[col]['stretch_goals'] for pair in matches)
                    out.append(f'| {label} | {len(matches)} | {won} | {starts} | {fmt(percent(won,starts))}% |')
        if 'evidence' in decision:
            out+=['',f"### {cname} gate calculation",'',
                  '| Measure | Improvement | Paired SE | Regression beyond 2 SE |',
                  '|---|---:|---:|---|']
            for key,row in decision['evidence'].items():
                out.append(f"| {key} | {fmt(row['improvement'])} | {fmt(row['se'])} | {'yes' if row['regressed'] else 'no'} |")
            out+=['','Positive values favour the candidate. Possessions are measured by distance outside 80–110. Rates are percentage points.']

    from .archery_check import table as archery_table
    out += archery_table(rows)
    out += summary_tables(rows,schedule)
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    tables=render()
    path=HERE/'TABLES.md'
    if args.check:
        assert path.read_text()==tables
    else:
        path.write_text(tables)
