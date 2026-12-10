"""Fit league possession values from observational soak records."""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from native.possession_values import MIN_SAMPLES, SCHEMA, bins, keys


def summary(points):
    n = len(points)
    return dict(n=n, mean=mean(points), se=stdev(points) / sqrt(n) if n > 1 else None)


def fit(paths, expected_ids=None, *, config='FINAL3_K10'):
    cells = defaultdict(list)
    pooled = []
    games = {}
    for path in sorted(paths):
        row = json.loads(gzip.decompress(path.read_bytes()))
        game_id = row['game_id']
        if (row['status'] != 'final' or row['invariants'] != 'passed'
                or row['config'] != config or game_id in games
                or not row.get('value_moments')):
            raise ValueError(f'ineligible training record {path}')
        games[game_id] = {key: row[key] for key in ('trace_hash', 'state_hash', 'config_digest', 'workbook_sha256')}
        for moment in row['value_moments']:
            cell = bins(moment['distance_m'], moment['lateral_m'], moment['tackle_count'],
                        moment['clock_ms'], moment['nearest_opponent_m'])
            points = moment['points']
            if not 0 <= moment['tackle_count'] < 3 or type(points) is not int or points < 0:
                raise ValueError(f'invalid possession sample in {path}')
            pooled.append(points)
            for key in keys(cell):
                cells[key].append(points)
    if expected_ids is not None and games.keys() != set(expected_ids):
        raise ValueError(f'training schedule mismatch: missing {sorted(set(expected_ids) - games.keys())}')
    if not pooled:
        raise ValueError('no possession samples')
    return dict(schema=SCHEMA, min_samples=MIN_SAMPLES, games=len(games),
                source_sha256=sha256(json.dumps(games, sort_keys=True).encode()).hexdigest(),
                pooled=summary(pooled), cells={key: summary(points) for key, points in cells.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('games', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--full-schedule', action='store_true')
    parser.add_argument('--config', default='FINAL3_K10')
    args = parser.parse_args()
    expected = None
    if args.full_schedule:
        from audit.native.soak.run import schedule

        expected = [game['id'] for game in schedule()]
    table = fit(args.games.glob('*.json.gz'), expected, config=args.config)
    raw = (json.dumps(table, indent=1, sort_keys=True) + '\n').encode()
    args.out.write_bytes(raw)
    digest = sha256(raw).hexdigest()
    for size in (5, 4, 3, 2):
        cells = [row for key, row in table['cells'].items() if key.count(':') + 1 == size]
        errors = [row['se'] for row in cells if row['se'] is not None]
        print(f'{size} fields: {len(cells)} cells, n={min(row["n"] for row in cells)}–{max(row["n"] for row in cells)}, '
              f'SE={min(errors, default=0):.6f}–{max(errors, default=0):.6f}')
    print(f'{table["games"]} games, {table["pooled"]["n"]} samples, SHA-256 {digest}')


if __name__ == '__main__':
    main()
