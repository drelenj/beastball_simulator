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
    lines.extend(['','## JET','',
                  '| Defence | Drives with JET snap | First motion m | Formation to snap ms | Shovels attempted | Completed | Intercepted | Dropped | Carrier metres |',
                  '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |'])
    for defense in ('FREE','MAN'):
        drives = [row for key,row in records.items() if key[1:3]==('JET',defense)]
        events = [e for row in drives for e in row.get('jet',())]
        snaps = [snap for row in drives if (snap := next((e['data'] for e in row.get('jet',())
                                                         if e['event']=='jet_snap'),None)) is not None]
        shovels = Counter(e['data']['outcome'] for e in events if e['event']=='jet_shovel')
        carries = [e['data']['metres'] for e in events if e['event']=='jet_carry']
        number = lambda xs: estimate(xs) if xs else '—'
        stats = [len(snaps),number([e['motion_m'] for e in snaps]),number([e['motion_ms'] for e in snaps]),
                 *(shovels[k] for k in ('attempted','completed','intercepted','dropped')),number(carries)]
        lines.append('| '+defense+' | '+' | '.join(map(str,stats))+' |')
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
