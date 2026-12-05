"""Validate the sweep and render seed-paired Keeper height estimates."""
import argparse
import gzip
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from .run import HEIGHTS, key, schedule

BANDS = (('under10','2'), ('10_to20','3'), ('20plus','4'))


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def measures(row):
    keepers, teams = row['keepers'], row['teams']
    saves = sum(p['saves'] for p in keepers)
    faced = sum(p['shots_faced'] for p in keepers)
    target = sum(p['on_target'] for p in keepers)
    event_saves = sum(p['on_target_event_saves'] for p in keepers)
    possessions = sum(t['possessions'] for t in teams)
    attempts = {band:sum(t['shot_attempts_by_band'].get(band,0) for t in teams)
                for band,_ in BANDS}
    n_shots = sum(attempts.values())
    stats = {
        'Box save rate':ratio(saves,faced),
        'Box saves / on-target':ratio(saves,target),
        'On-target event save rate':ratio(event_saves,target),
        'Shots faced / Keeper':faced/2,
        'On-target faced / Keeper':target/2,
        'Saves / Keeper':saves/2,
        'Points / team':sum(t['points'] for t in teams)/2,
        'Possessions / team':possessions/2,
        'Possessions ending in attempt':ratio(sum(t['possessions_ending_in_attempt'] for t in teams),possessions),
    }
    for band,points in BANDS:
        stats[f'{points}-point shot attempts / team'] = attempts[band]/2
        stats[f'{points}-point shot share'] = ratio(attempts[band],n_shots)
    for band in ('throw_2','throw_3','throw_4','carry'):
        stats[f'{band} goals conceded / Keeper'] = sum(
            p['goals_against_by_band'].get(band,0) for p in keepers)/2
    return stats


def observations(values):
    return [v for v in values if v is not None]


def seed_means(values):
    groups = {}
    for (seed,_), value in values.items():
        if value is not None:
            groups.setdefault(seed,[]).append(value)
    return [mean(group) for group in groups.values()]


def mean_or_none(values):
    return mean(values) if values else None


def deviation(values):
    return stdev(values) if len(values)>1 else None


def error(values):
    return stdev(values)/sqrt(len(values)) if len(values)>1 else None


def format_value(value):
    return '—' if value is None else f'{value:.5f}'


def read(root,pilot=False):
    expected = {key(row) for row in schedule(pilot)}
    records = {}
    for path in sorted(root.glob('*.json.gz')):
        row = json.loads(gzip.decompress(path.read_bytes()))
        match = key(tuple(row[k] for k in ('height','seed','order')))
        if (match not in expected or match in records or path.name != match+'.json.gz'
                or row['status'] != 'final' or row['invariants'] != 'passed'):
            raise ValueError(f'unexpected match record: {path}')
        records[match] = row
    if records.keys()!=expected:
        raise ValueError(f'missing {len(expected-records.keys())} match records')
    return list(records.values())


def render(records,pilot=False):
    heights = [h for h in HEIGHTS if any(r['height']==h for r in records)]
    lines = [
        '# RB-3.44 Keeper height sweep','',
        f"**{len(records)} completed full matches**. " + ('Local pilot.' if pilot else 'Full schedule.'),
        'The primary rate is the historical Keeper box saves divided by shots faced at release. '
        'Each match pools the two teams’ Keeper counts. The secondary box ratio uses the same numerator '
        'and an on-target denominator. The event save rate uses only adjudicated on-target Keeper touches '
        'that deny the goal. The existing shot adjudication counts realised goals and projectiles whose '
        'unobstructed trajectories cross the goal mouth. Rates are fractions.',
        'Shot-band shares use the historical box shot-attempt bands. Each match contributes one measurement. '
        'The SD uses individual matches. For SE, the two side orders share a seed and are averaged within seed; '
        'height differences pair the same seed and side order before that averaging. A missing denominator '
        'excludes that observation. Dashes indicate undefined statistics.','',
    ]
    values = {}
    for row in records:
        for metric,value in measures(row).items():
            values.setdefault(metric,{}).setdefault(row['height'],{})[row['seed'],row['order']] = value
    for metric,groups in values.items():
        lines += [f'## {metric}', '',
                  '| Height m | Matches | Mean | Match SD | SE | Δ from previous height | Paired SE | Pairs |',
                  '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        prior = None
        for height in heights:
            current = groups[height]
            usable = observations(current.values())
            deltas = {} if prior is None else {
                k:value-prior[k] for k,value in current.items()
                if value is not None and prior.get(k) is not None}
            paired = seed_means(deltas)
            stats = (mean_or_none(usable),deviation(usable),error(seed_means(current)),
                     mean_or_none(paired),error(paired))
            cells = ' | '.join(map(format_value,stats))
            lines.append(f'| {height} | {len(usable)} | {cells} | {len(paired) if prior is not None else "—"} |')
            prior = current
        lines.append('')
    cpu = mean(r['cpu_s'] for r in records)
    lines.extend([f'Mean **{cpu:.2f} CPU seconds per match**. '
                  f'Total observed CPU time **{sum(r["cpu_s"] for r in records)/3600:.2f} hours**.',
                  f"Shots with no Keeper assigned at release **{sum(r['unassigned_shots'] for r in records)}**.",''])
    return '\n'.join(lines)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--pilot',action='store_true')
    args=p.parse_args()
    args.output.write_text(render(read(args.directory,args.pilot),args.pilot))
