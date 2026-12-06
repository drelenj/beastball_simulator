"""Validate the complete RB-3.46 schedule and render seeded paired estimates."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean

from audit.native.lab43.collect import METRICS as LAB43_METRICS, estimate

from .contact import BLOCK_OUTCOMES
from .run import schedule

KEYS = ('scenario','arm','offense','defense','mirror','seed')


def compact(row):
    # The raw decision events stay in the gzip records. Keep only the values
    # needed by the tables so the collector can read the whole schedule.
    row['first_play'].pop('directives')
    row['drive'].pop('directives')
    row.pop('jet')
    contact = row['contact']
    contact['selection_counts'] = Counter((event['data']['domain'],event['data']['chosen'])
                                          for event in contact.pop('events')['contact_decision'])
    contact['broken_tackle_count'] = len(contact.pop('broken_tackles'))
    contact.pop('strips')
    return row


def read(directory, pilot, *, compact_rows=False):
    expected = set(schedule(pilot))
    records = {}
    for path in sorted(directory.glob('*.json.gz')):
        row = json.loads(gzip.decompress(path.read_bytes()))
        key = tuple(row[k] for k in KEYS)
        if key not in expected or key in records or path.name != '-'.join(map(str,key))+'.json.gz':
            raise ValueError(f'unexpected record {path}')
        records[key] = compact(row) if compact_rows else row
    if records.keys() != expected:
        raise ValueError(f'missing {len(expected-records.keys())} drives')
    return records


def metrics(records):
    fouls = sorted({reason for row in records.values() for reason in row['contact']['fouls']})
    return {
        **LAB43_METRICS,
        **{field.replace('_',' '):(lambda r,field=field:r['contact'][field])
           for field in ('blocks_engaged','offball_contacts','hit_sticks',
                         'contact_decisions','tackle_engagements_ended','strips_with_brace',
                         'strips_without_brace')},
        'Broken tackles':lambda r:r['contact']['broken_tackle_count'],
        'Block engagement seconds':lambda r:sum(r['contact']['block_durations_ms'])/1000,
        **{f'Block outcome {outcome}':(lambda r,outcome=outcome:r['contact']['block_outcomes'].get(outcome,0))
           for outcome in (*BLOCK_OUTCOMES,'unclassified')},
        **{f'Foul {foul}':(lambda r,foul=foul:r['contact']['fouls'].get(foul,0)) for foul in fouls},
        'Illegal-contact fouls':lambda r:sum(r['contact']['illegal_contact_fouls'].values()),
    }


def render(records, pilot):
    lines = ['# RB-3.46 contact lab','',
             f'**{len(records):,} drives**. '+('Local pilot.' if pilot else 'Full schedule.'),
             'Mean ± standard error. Each seed averages the two mirrors.',
             'Matched OLD cells use the same spot, play, defence, mirror and seed.',
             'Every play also has a within-engine comparison to FREE/FREE. Rates are fractions.','']
    grouped = defaultdict(list)
    for key,row in sorted(records.items()):
        grouped[key[:4]].append(row)
    measures = metrics(records)
    for cell, rows in grouped.items():
        scenario,arm,offense,defense = cell
        lines += [f'## {scenario} · {arm} · {offense} / {defense}','',
                  '| Metric | Pooled | N | M | Δ vs matched OLD | Δ vs own FREE/FREE |',
                  '| --- | --- | --- | --- | --- | --- |']
        for label, compute in measures.items():
            mirrors = {m:[] for m in ('N','M')}
            deltas = defaultdict(list)
            base = defaultdict(list)
            for row in rows:
                mirror,seed = row['mirror'],row['seed']
                value = compute(row)
                mirrors[mirror].append(value)
                old = records.get((scenario,'OLD',offense,defense,mirror,seed))
                if old is not None:
                    deltas[seed].append(value-compute(old))
                base[seed].append(value-compute(records[scenario,arm,'FREE','FREE',mirror,seed]))
            cells = [estimate([mean(pair) for pair in zip(mirrors['N'],mirrors['M'],strict=True)]),
                     estimate(mirrors['N']),estimate(mirrors['M']),
                     estimate(list(map(mean,deltas.values()))) if deltas else '—',
                     estimate(list(map(mean,base.values())))]
            lines.append('| '+' | '.join((label,*cells))+' |')
        lines.append('')

    lines += ['## Contact decision selections','',
              '| Arm | Domain | Selected label | Count |','| --- | --- | --- | ---: |']
    selections = Counter()
    for row in records.values():
        for (domain,label),count in row['contact']['selection_counts'].items():
            selections[row['arm'],domain,label] += count
    for (arm,domain,label),count in sorted(selections.items()):
        lines.append(f'| {arm} | {domain} | {label} | {count} |')
    lines += ['', '## Timing','', '| Arm | Drives | Mean CPU seconds |',
              '| --- | ---: | ---: |']
    for arm in ('OLD','NEW'):
        timing = [r['cpu_s'] for r in records.values() if r['arm']==arm]
        lines.append(f'| {arm} | {len(timing)} | {mean(timing):.4f} |')
    return '\n'.join((*lines,''))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    args.output.write_text(render(read(args.directory,args.pilot,compact_rows=True),args.pilot))
