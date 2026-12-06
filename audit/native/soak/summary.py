"""Summarize possession-ending boundaries from saved soak records."""
from collections import Counter
import gzip
import json

BOUNDARY_KEEP_METRIC = 'boundary_after_pass'
BOUNDARY_METRICS = (BOUNDARY_KEEP_METRIC,'boundary_after_attempt','boundary_after_control',
                    'boundary_unclassified')


def boundary_counts(possessions):
    counts = {name:0 for name in BOUNDARY_METRICS}
    for row in possessions:
        if row['end_reason'] in ('boundary','out_of_bounds'):
            terminal = row.get('terminal')
            key = f'boundary_after_{terminal}'
            counts[key if key in counts else 'boundary_unclassified'] += 1
    return counts


def summarize(directory, config):
    counts = Counter(dict.fromkeys(BOUNDARY_METRICS,0))
    games = excluded = 0
    for path in sorted(directory.glob('*.json.gz')):
        with gzip.open(path,'rt') as handle:
            row = json.load(handle)
        if row['config'] != config:
            raise ValueError(f'{path} belongs to {row["config"]}')
        if row['status']!='final' or row['invariants']!='passed':
            excluded += 1
            continue
        counts.update(boundary_counts(row['box_score']['possessions']))
        games += 1
    return dict(config=config,games=games,excluded=excluded,
                boundary_keep_metric=BOUNDARY_KEEP_METRIC,boundaries=dict(counts),
                per_team_game={key:value/(2*games) if games else None for key,value in counts.items()})
