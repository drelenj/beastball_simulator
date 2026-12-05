"""Validate coverage and render paired tables for the full lab or local pilot."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import mean, stdev
from math import sqrt

from .run import schedule


BASE = ('FREE','FREE')
METRICS = {
    'R2 violations':lambda r:sum(e['rule']=='R2' for e in r.get('snap_violations',())),
    'R3 violations':lambda r:sum(e['rule']=='R3' for e in r.get('snap_violations',())),
    'First-play metres':lambda r:r['first_play']['metres'],
    'First-play tackle rate':lambda r:r['first_play']['end_reason']=='tackle',
    'First-play score rate':lambda r:r['first_play']['end_reason']=='score',
    'Drive points':lambda r:r['drive']['points'],
    'Score rate':lambda r:r['drive']['points']>0,
    'Carry-goal rate':lambda r:any(x['team']=='A' and x['method']=='carry' for x in r['drive']['score']),
    **{f'{team} Archer {metric.replace("_"," ")}':
       (lambda r,team=team,metric=metric:r['archer'][team][metric])
       for team in ('A','B') for metric in ('arrows','freezes','carrier_freezes','off_ball_freezes',
                                          'freeze_fumbles','freeze_turnovers','freeze_points_left')},
    **{f'{reason} rate':(lambda r,reason=reason:r['drive']['end_reason']==reason)
       for reason in ('tackle','interception','out_of_bounds','fumble','play_clock','other_turnover')},
}


def estimate(values):
    se = stdev(values)/sqrt(len(values)) if len(values)>1 else 0.
    return f'{mean(values):.4f} ± {se:.4f}'


def read(directory,pilot):
    records = {}
    expected = set(schedule(pilot))
    def key(r):
        return tuple(r[k] for k in ('scenario','offense','defense','mirror','seed'))
    for path in sorted(directory.glob('*.json.gz')):
        result = json.loads(gzip.decompress(path.read_bytes()))
        row = key(result)
        if row not in expected or row in records or path.name != '-'.join(map(str,row))+'.json.gz':
            raise ValueError(f'unexpected record {path}')
        records[row] = result
    if records.keys()!=expected:
        raise ValueError(f'missing {len(expected-records.keys())} drives')
    return records


def render(records,pilot):
    lines=['# RB-3.43 start-of-drive lab','',
           f'**{len(records):,} completed drives**. '+('Local pilot.' if pilot else 'Full schedule.'),
           'Mean ± standard error. Rates are fractions. Differences are paired to FREE/FREE by seed and mirror.',
           'For pooled estimates the two mirrors are averaged within seed before computing the SE.','']
    groups = sorted({key[:3] for key in records})
    for scenario,offense,defense in groups:
        lines += [f'## {scenario} · {offense} / {defense}','',
                  '| Metric | Pooled | Δ vs FREE/FREE | N | N Δ | M | M Δ |',
                  '| --- | --- | --- | --- | --- | --- | --- |']
        keys = sorted((key[3],key[4]) for key in records if key[:3]==(scenario,offense,defense))
        for metric, fn in METRICS.items():
            by_mirror = {m:[] for m in ('N','M')}
            delta = {m:[] for m in ('N','M')}
            for mirror,seed in keys:
                value = fn(records[scenario,offense,defense,mirror,seed])
                base = fn(records[scenario,*BASE,mirror,seed])
                by_mirror[mirror].append(value)
                delta[mirror].append(value-base)
            pooled = lambda values:[mean(pair) for pair in zip(values['N'],values['M'],strict=True)]
            cells = [pooled(by_mirror),pooled(delta),by_mirror['N'],delta['N'],by_mirror['M'],delta['M']]
            lines.append('| '+metric+' | '+' | '.join(estimate(values) for values in cells)+' |')
        lines.append('')
    counts = Counter()
    endings = Counter()
    for row in records.values():
        for event in row['drive']['directives']:
            data = event['data']
            if event['event']=='play_directive_decision':
                counts[data['job'],'turns'] += 1
                counts[data['job'],'chosen'] += data['chosen']
                counts[data['job'],'offered'] += data['offered']
            else:
                endings[data['reason']] += 1
    lines += ['## Drive directives','',
              '| Job | Turns | Offered | Chosen | Offered and declined | Withheld |',
              '| --- | ---: | ---: | ---: | ---: |']
    for job in sorted({job for job,_ in counts}):
        offered,chosen = counts[job,'offered'],counts[job,'chosen']
        lines.append(f"| {job} | {counts[job,'turns']} | {offered} | {chosen} | {offered-chosen} | {counts[job,'turns']-offered} |")
    jets = [e for row in records.values() for e in row.get('jet',())]
    lines += ['', '## JET first snap', '',
              '| Defence | Snaps | Motion m | Formation to snap ms | Lane clearance m | Runner m/s at snap secure | Forward at secure m | Lateral at secure m (absolute) | Fallback | Other snap control |',
              '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    exchange_lines = ['','| Defence | Exchange | Attempts | Completed | Intercepted | Dropped | Runner release m/s | Flight ms | Flight m |',
                      '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    number = lambda xs: estimate(xs) if xs else '—'
    for defense in ('FREE','MAN'):
        first = []
        for key,row in records.items():
            if key[1:3] != ('JET',defense):
                continue
            snap = next((e['data'] for e in row['jet'] if e['event']=='jet_snap'),None)
            if snap:
                first.extend(e for e in row['jet'] if e['data']['restart_id']==snap['restart_id'])
        snaps = [e['data'] for e in first if e['event']=='jet_snap']
        secures = [e['data'] for e in first if e['event']=='jet_snap_secure']
        outcomes = [e['data'] for e in first if e['event']=='jet_exchange']
        stats = [len(snaps), *(number([e[k] for e in snaps]) for k in ('motion_m','motion_ms','lane_clearance_m')),
                 *(number([e[k] for e in secures]) for k in ('runner_speed_mps','forward_m')),
                 number([abs(e['lateral_m']) for e in secures]),
                 *(sum(e['outcome']==k for e in outcomes) for k in ('fallback','snap_other_control'))]
        lines.append('| '+defense+' | '+' | '.join(map(str,stats))+' |')
        for kind in ('handoff','toss'):
            by_kind = [e for e in outcomes if e['kind']==kind]
            terminal = [e for e in by_kind if e['outcome'] in ('completed','intercepted','dropped')]
            stats = [*(sum(e['outcome']==k for e in by_kind) for k in ('attempted','completed','intercepted','dropped')),
                     number([e['runner_speed_mps'] for e in by_kind if e['outcome']=='attempted']),
                     number([e['flight_ms'] for e in terminal]),number([e['flight_m'] for e in terminal])]
            exchange_lines.append('| '+' | '.join(map(str,(defense,kind,*stats)))+' |')
    lines += exchange_lines
    jet_endings = Counter(e['data']['outcome'] for e in jets if e['event']=='jet_carry')
    lines += ['', 'JET carrier endings. ' + ', '.join(f'{k} {v}' for k,v in sorted(jet_endings.items()))]
    lines += ['', 'Directive endings by reason. ' + ', '.join(f'{k} {v}' for k,v in sorted(endings.items())), '',
              f"Mean CPU seconds per drive **{mean(r['cpu_s'] for r in records.values()):.4f}**.",
              '']
    return '\n'.join(lines)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--pilot',action='store_true')
    args=p.parse_args()
    args.output.write_text(render(read(args.directory,args.pilot),args.pilot))
