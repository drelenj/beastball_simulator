"""Render the available RB-3.41 observations from completed matches."""
import csv
import gzip
import json
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from audit.native.blitz1.run import HERE
from audit.native.blitz1.trial import CATCH_ARMS, PARITY_ARMS
from audit.native.blitz1.league import material
from native.ladder import catch_capacity, catch_exponent

ROOT = Path(__file__).parent
BANDS = ('<.60', '.60–.69', '.70–.79', '.80+')
ARMS = ('FINAL2', *PARITY_ARMS, *CATCH_ARMS)


def band(value):
    return BANDS[sum(value >= threshold for threshold in (.6,.7,.8))]


def security(book):
    roster = material(book)
    rows = ['| Arm | Catching | Players | 40 m/s | 55 m/s | 70 m/s |',
            '|---|---|---:|---:|---:|---:|---:|']
    for arm in ('FINAL2', *CATCH_ARMS):
        flags = CATCH_ARMS.get(arm, ())
        for group in BANDS:
            skills = [r['catching'] for r in roster.values() if band(r['catching']) == group]
            values = []
            for speed in (40, 55, 70):
                energy = .5*.4*speed**2
                values.append(mean(1/(1+(energy/catch_capacity(s,.4,.4,flags))**catch_exponent(flags))
                                   for s in skills))
            rows.append(f'| {arm} | {group} | {len(skills)} | '+' | '.join(f'{v:.2%}' for v in values)+' |')
    return '\n'.join(rows)+'\n'


def summarize(row):
    result=[]
    witness=row['blitz']
    skills=witness['catching']
    strength=row.get('strength')
    stronger=row.get('stronger') if strength and strength[0]!=strength[1] else None
    strong_margin=(row['score'][stronger]-row['score']['B' if stronger=='A' else 'A']) if stronger else None
    for team in row['box']['teams']:
        side=team['team']
        breakdown=Counter()
        for p in row['box']['players']:
            if p['team'] != side:
                continue
            for kind in ('attempted_by_target','completed_by_target'):
                for receiver, count in p[kind].items():
                    group=band(skills[receiver]) if receiver in skills else 'unattributed'
                    breakdown[f'{kind}/{group}']+=count
            if p['player'] in skills:
                breakdown[f"drops/{band(skills[p['player']])}"]+=p['drops']
        shots=[s for s in witness['shots'] if s['keeper'].startswith(side+':') and 'save' in s]
        ends=Counter(p['end_reason'] for p in row['box']['possessions'] if p['team']==side)
        bounds=Counter(f"{e['kind']}/{e['line']}" for e in witness['boundary'] if e['last_touch']==side)
        result.append(dict(arm=row['arm'], game=row['id'], seed=row['seed'], side=side,
            team=team['team_name'], stronger_margin=strong_margin, points=row['score'][side], possessions=team['possessions'],
            attempts=team['possessions_ending_in_attempt'], interceptions=team['interceptions'],
            interception_turnovers=team['turnovers_by_type'].get('interception',0),
            passes_attempted=team['passes_attempted'],passes_completed=team['passes_completed'],drops=team['drops'],
            play_clock=team['turnovers_by_type'].get('play_clock',0), boundary=sum(bounds.values()),
            carry_goals=team['goals_by_method'].get('carry',0),
            stretch_starts=sum(s['player'].startswith(side+':') for s in witness['stretches']),
            stretch_goals=sum(s['player'].startswith(side+':') and s['outcome']=='goal' for s in witness['stretches']),
            box_saves=team['saves'],box_faced=team['shots_faced'],event_saves=sum(s['save'] for s in shots),
            event_faced=len(shots),arrows=team['arrows_fired'],freezes=team['freezes'],
            illegal=team['illegal_arrows'], cpu_s=row['cpu_s'],
            freeze_points=sum(e['data']['cost'] for e in witness['budget']
                              if e['event']=='blitz_freeze_charge' and e['data']['team']==side),
            **{f'end/{k}':v for k,v in ends.items()}, **{f'boundary/{k}':v for k,v in bounds.items()},
            **{f'points/{k}':v for k,v in team['scoring_points_by_method'].items()}, **breakdown))
    return result


def compare(raw, ids, arm, label):
    matched=[(raw['FINAL2',g],raw[arm,g]) for g in ids if ('FINAL2',g) in raw and (arm,g) in raw]
    out=[f'### {label} ({len(matched)}/{len(ids)} paired games)','']
    if not matched:
        return out+['NOT RUN','']
    metrics=[]
    for control,test in matched:
        pair=[]
        for r in (control,test):
            teams=summarize(r)
            combined={k:mean(t.get(k,0) for t in teams) for k in set().union(*(t.keys() for t in teams))
                      if k not in ('arm','game','seed','side','team','stronger_margin')}
            for numerator, denom, output in (('attempts','possessions','attempt_share_pct'),
                 ('box_saves','box_faced','box_save_pct'),('event_saves','event_faced','event_save_pct'),
                 ('passes_completed','passes_attempted','pass_completion_pct')):
                combined[output]=100*combined[numerator]/combined[denom] if combined[denom] else None
            combined['stronger_margin']=teams[0]['stronger_margin']
            pair.append(combined)
        metrics.append(pair)
    out+=['| Measure | Games | FINAL2 | Trial | Paired change | SE |','|---|---:|---:|---:|---:|---:|']
    for k in sorted(set().union(*(set(a)|set(b) for a,b in metrics))):
        values=[(a.get(k,0),b.get(k,0)) for a,b in metrics if a.get(k,0) is not None and b.get(k,0) is not None]
        if values:
            a,b=zip(*values)
            changes=[y-x for x,y in values]
            error=f'{stdev(changes)/sqrt(len(changes)):.2f}' if len(changes)>1 else '—'
            out.append(f'| {k} | {len(values)} | {mean(a):.2f} | {mean(b):.2f} | {mean(changes):+.2f} | {error} |')
    return out+['']


def render(book):
    raw={}
    for path in HERE.joinpath('raw').glob('*.json.gz'):
        if any(path.name.startswith(arm+'-') for arm in ARMS):
            r=json.loads(gzip.decompress(path.read_bytes()))
            assert r['status']=='final' and r['invariants']=='passed'
            raw[r['arm'],r['id']]=r
    results=[t for key in sorted(raw) for t in summarize(raw[key])]
    if results:
        columns=list(results[0])
        extras=sorted(set().union(*(r.keys() for r in results))-set(columns))
        with (ROOT/'per-game.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=columns+extras,lineterminator="\n")
            writer.writeheader()
            writer.writerows(results)
    schedule=json.loads((HERE/'schedule.json').read_text())
    wide=[g['id']+suffix for g in schedule if g['split']=='dev' and g['band']=='wide' for suffix in ('','-seed2')]
    out=['# RB-3.41 trial measures','',
         'Counts are per team per game except CPU seconds and signed stronger-team margin. Rates are percentages.',
         'The pair is the independent sampling unit. Exact preseason starter-strength ties have no signed stronger-team margin. Named box scores and event witnesses are in the raw records.',
         'Pass attempts are grouped by intended recipient, completions by actual teammate who secured the pass, and drops by intended recipient.', '',
         '## Catch security at a 0.4 normalized miss and 0.4 kg ball','',security(book)]
    for arm in PARITY_ARMS:
        out+=compare(raw,wide,arm,arm+' wide DEV')
    for split in ('dev','holdout'):
        ids=[g['id'] for g in schedule if g['split']==split]
        for arm in CATCH_ARMS:
            out+=compare(raw,ids,arm,arm+' '+split.upper())
    (ROOT/'TABLES.md').write_text('\n'.join(out))


if __name__=='__main__':
    import sys
    render(sys.argv[1])
