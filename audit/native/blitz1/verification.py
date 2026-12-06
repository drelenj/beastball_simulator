"""Offline paired estimates, using match as the sampling unit for both team rows."""
import csv
from audit.native.soak.summary import BOUNDARY_METRICS
from collections import Counter
from math import sqrt
from statistics import mean, median, stdev
from .run import HERE


def jackknife(pairs, statistic):
    if not pairs:
        return None, None
    def diff(sample):
        ref=statistic([a for a,_ in sample])
        arm=statistic([b for _,b in sample])
        return None if arm is None or ref is None else arm-ref
    estimate=diff(pairs)
    if len(pairs)<2 or estimate is None:
        return estimate,None
    reduced=[diff(pairs[:i]+pairs[i+1:]) for i in range(len(pairs))]
    if None in reduced:
        return estimate,None
    center=mean(reduced)
    return estimate,sqrt((len(pairs)-1)/len(pairs)*sum((x-center)**2 for x in reduced))


def summary_tables(rows,schedule):
    from .reduce import D1_IDS, fmt, keeper, metrics, paired, percent
    out=['','## Paired Keeper changes','',
         '| Build difference | Common games | Box save change, pp ± SE | Event save change, pp ± SE | Reachable change, pp ± SE | Clock turnovers/team Δ ± SE |',
         '|---|---:|---:|---:|---:|---:|']
    common=[i for i in D1_IDS if all((a,i) in rows for a in ('A6','B4','R3','E1'))]
    for a,b in [('A6','B4'),('B4','R3'),('R3','E1'),('A6','E1')]:
        pairs=[(keeper(rows[a,i]),keeper(rows[b,i])) for i in common]
        deltas=[]
        for num,den in [('box_saves','box_faced'),('event_saves','event_faced'),('reachable','projected')]:
            deltas.append(paired([100*(y[num]/y[den]-x[num]/x[den]) for x,y in pairs if x[den] and y[den]]))
        deltas.append(paired([(y['clock']-x['clock'])/2 for x,y in pairs]))
        out.append(f'| {b} − {a} | {len(pairs)} | '+' | '.join(deltas)+' |')
    out+=['','## Matched event saves by shot distance','',
          '| Build | <10 m, saved / faced | 10–20 m | 20 m+ | Saved on projected target / on target |',
          '|---|---|---|---|---|']
    distributions={}
    for arm in ('A6','B4','R3','E1'):
        bands=[Counter() for _ in range(3)]
        for gid in common:
            k=rows[arm,gid]['diagnosis']['keepers']
            for number,b in enumerate((2,3,4)):
                c=k['by_band'].get(str(b),{})
                for key in ('faced','saves','on_target'):
                    bands[number][key]+=c.get(key,0)
        overall=sum(c['faced'] for c in bands)
        out.append('| '+arm+' | '+' | '.join(f"{c['saves']} / {c['faced']}" for c in bands)+
                   f" | {sum(c['saves'] for c in bands)} / {sum(c['on_target'] for c in bands)} |")
        if overall and all(c['faced'] for c in bands):
            distributions[arm]=[(c['faced']/overall,c['saves']/c['faced']) for c in bands]
    out+=['', 'The following split attributes each change in overall event saves per faced shot to distance mix and to conversion within distance bands. It uses the average of the two arms’ band weights and rates.',
          '', '| Build difference | Distance mix, pp | Within-band rates, pp | Total, pp |','|---|---:|---:|---:|']
    for a,b in [('A6','B4'),('B4','R3'),('R3','E1'),('A6','E1')]:
        if a not in distributions or b not in distributions:
            continue
        terms=list(zip(distributions[a],distributions[b]))
        mix=100*sum((wb-wa)*(rb+ra)/2 for (wa,ra),(wb,rb) in terms)
        within=100*sum((wb+wa)*(rb-ra)/2 for (wa,ra),(wb,rb) in terms)
        out.append(f'| {b} − {a} | {mix:.2f} | {within:.2f} | {mix+within:.2f} |')
    out+=['','## Keeper release state on matched games','',
          '| Build | Moving-speed P10 / P50 / P90 m/s | Median start depth m | Median lateral offset m | Median required reach m | Median reaction s | Reachable shots by observed outcome |',
          '|---|---|---:|---:|---:|---:|---|']
    def q(xs,p):
        if not xs:return None
        ys=sorted(xs)
        at=p*(len(ys)-1)
        i=int(at)
        return ys[i]+(ys[min(i+1,len(ys)-1)]-ys[i])*(at-i)
    for arm in ('A6','B4','R3','E1'):
        rs=[rows[arm,g] for g in common]
        speeds=[x['speed'] for r in rs for x in (r.get('rb336',{}).get('shots') or r.get('blitz',{}).get('shots',[]))]
        w=[x for r in rs for x in r['keeper'] if 'x' in x]
        def p50(xs):
            return fmt(q(xs,.5))
        causes=Counter(x.get('cause','unclassified') for x in w if x.get('reachable'))
        out.append(f"| {arm} | "+' / '.join(fmt(q(speeds,p)) for p in (.1,.5,.9))+
                   f" | {p50([min(abs(x['x']),abs(100-x['x'])) for x in w])} | {p50([abs(x['y_at_release']-50) for x in w])} | {p50([x['needed_m'] for x in w])} | {p50([x['reaction_s'] for x in w])} | {dict(sorted(causes.items()))} |")
    out+=['','Depth, offset and reaction are measured on on-target shots with reconstructed release geometry. A6 saved its above-threshold count but omitted individual release speeds.']
    out+=['','## Clock and extension witnesses','',
          'Exact state at expiry is in the individual game JSON. The motion column below averages over the carrier-present samples of each expiry. An empty hand sample never counts as stationary.',
          '', '| Arm | Expiries | Ball x<50 / x>50 / centre | Brake in last 5 s | Turn-away in last 5 s | Last 5 s mean carrier speed <1 m/s | Goals / stretch starts | Motor clamp at start / during |',
          '|---|---:|---|---|---|---|---|---|']
    for arm in ('B4','R3','E1','FINAL'):
        data=[r['blitz'] for (name,_),r in rows.items() if name==arm and 'blitz' in r]
        exp=[e for w in data for e in w['expiries']]
        st=[s for w in data for s in w['stretches']]
        # Older captures have coordinates but no orientation. Use fixed pitch halves for all.
        counts=Counter('left' if e['ball'][0]<50 else 'right' if e['ball'][0]>50 else 'centre' for e in exp)
        def seen(key, source):
            return f"{sum(bool(x[key]) for x in source if key in x)}/{sum(key in x for x in source)}"
        speeds=[[v for _,_,v in e['speeds'] if v is not None] for e in exp]
        speeds=[mean(v) for v in speeds if v]
        out.append(f"| {arm} | {len(exp)} | {counts['left']} / {counts['right']} / {counts['centre']} | {seen('brake_last_5s',exp)} | {seen('turn_last_5s',exp)} | {sum(v<1 for v in speeds)}/{len(speeds)} | {sum(s['outcome']=='goal' for s in st)}/{len(st)} | {seen('motor_aim_clamped',st)} / {seen('clamps_during',st)} |")
    strength={r['id']:float(r['ovr']) for r in csv.DictReader((HERE/'player_ovr.csv').open())}
    def game_metrics(row,game):
        m=metrics(row,game)
        score=[row['score'][t] for t in 'AB']
        values=[]
        for t in 'AB':
            players=[p for p in row['box']['players'] if p['team']==t and p['role']!='archer' and p['live_ms']]
            values.append(sum(p['live_ms']*strength[p['player'].split(':',1)[1]] for p in players)/sum(p['live_ms'] for p in players))
        gap=values[0]-values[1]
        margin=score[0]-score[1]
        m.update(scores=score,gap=gap,margin=margin,fav_win=(margin*gap>0))
        log=row.get('blitz',{})
        events=log.get('budget',[])
        is_new='blitz_freeze_budget' in row.get('config',{}).get('rb333',())
        freezes=[e for e in events if e['event']=='freeze']
        m.update(carrier_freezes=sum(e['data'].get('was_carrier',False) for e in freezes)/2,
                 offball_freezes=sum(not e['data'].get('was_carrier',False) for e in freezes)/2,
                 inert_hits=sum(i['outcome']=='inert' for i in log['impacts'])/2 if 'impacts' in log else None,
                 budget_inert_hits=sum(e['event']=='blitz_arrow_inert' and e['data'].get('reason')=='insufficient_points' for e in events)/2)
        charges=[e for e in events if e['event']=='blitz_freeze_charge']
        m['budget_spent']=sum(e['data']['cost'] for e in charges)/2 if is_new else len(freezes)/2
        for minute in range(10):
            source=charges if is_new else freezes
            m[f'spent_minute_{minute+1}']=sum((e['data']['cost'] if is_new else 1) for e in source
                if e['period']<=4 and min(9,(600000-e['remaining_ms'])//60000)==minute)/2
        shots=[s for s in log.get('shots',[]) if 'save' in s]
        m['keeper_event']=percent(sum(s['save'] for s in shots),len(shots))
        return m
    def slope(ms):
        if len(ms)<2:return None
        # Symmetric team contrast gives zero expected margin for zero strength difference.
        return sum(m['gap']*m['margin'] for m in ms)/sum(m['gap']**2 for m in ms) if any(m['gap'] for m in ms) else None
    def favorite(ms,lo,hi):
        selected=[m for m in ms if lo<=abs(m['gap'])<hi]
        return percent(sum(m['fav_win'] for m in selected),len(selected))
    stats={
        'median team points':lambda ms:median(s for m in ms for s in m['scores']),
        'team score SD':lambda ms:stdev(s for m in ms for s in m['scores']),
        'median absolute margin':lambda ms:median(abs(m['margin']) for m in ms),
        'games within 5 (%)':lambda ms:mean(m['within_5'] for m in ms),
        'margin / minutes-weighted OVR point (through origin)':slope,
        'favourite wins, 1 ≤ gap < 3 (%)':lambda ms:favorite(ms,1,3),
        'favourite wins, 4 ≤ gap < 6 (%)':lambda ms:favorite(ms,4,6),
        'favourite wins, gap ≥ 10 (%)':lambda ms:favorite(ms,10,float('inf'))}
    for split in ('dev','holdout'):
        pairs=[(game_metrics(rows['E1',gid],g),game_metrics(rows['FINAL',gid],g)) for gid,g in schedule.items()
               if g['split']==split and ('E1',gid) in rows and ('FINAL',gid) in rows]
        out+=['', f'## FINAL versus E1, {split.upper()}','',
              f'{len(pairs)} completed paired games. Final verification uses the frozen schedule. Changes in score distribution and favourite win shares are descriptive.',
              '', '| Metric | E1 | FINAL | Change ± paired SE |','|---|---:|---:|---:|']
        if not pairs:
            out+=['| All measures | — | — | NOT RUN |']
            continue
        keys=['possessions','points','interceptions','boundary',*BOUNDARY_METRICS,'clock','attempt_share','arrows','illegal_arrows','freezes',
              'carrier_freezes','offball_freezes','inert_hits','budget_inert_hits','budget_spent','keeper_box','keeper_event','cpu_s']
        keys+=sorted({k for pair in pairs for m in pair for k in m if k.startswith(('scoring_','loss_','spent_minute_'))})
        for key in keys:
            data=[(a.get(key,0),b.get(key,0)) for a,b in pairs if a.get(key,0) is not None and b.get(key,0) is not None]
            if data:
                out.append(f"| {key} | {fmt(mean(v for v,_ in data))} | {fmt(mean(v for _,v in data))} | {paired([b-a for a,b in data])} |")
        for title,stat in stats.items():
            a=stat([r for r,_ in pairs])
            b=stat([r for _,r in pairs])
            change,err=jackknife(pairs,stat)
            out.append(f'| {title} | {fmt(a)} | {fmt(b)} | {fmt(change)} ± {fmt(err)} |')
    return out
