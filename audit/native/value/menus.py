"""Record every PRISM carrier menu in a single explicitly named game."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from statistics import median

from audit.native.soak.run import match_inputs, schedule
from native.cognition import decide
from native.oracle.snapshot import Build


def play(config, game, *, require_points=False):
    cfg, rosters = match_inputs(config, game['teams'])
    driver = Build(game['seed'], cfg, rosters).create(record=False)
    port = driver.port
    rows = []

    def observe(view, belief, _):
        intent, record = decide(view, belief, learned_values=port.learned_values,
                                possession_values=port.possession_values)
        for menu in record.get('core_menus', ()):
            if menu['stage'] != 'carrier':
                continue
            options = menu['options']
            scales = menu.get('scales', [None] * len(options))
            if require_points and (len(scales) != len(options) or any(s != 'points' for s in scales)):
                raise AssertionError(f'carrier menu at {view.observation_id} mixes scales: {scales}')
            rows.append(dict(athlete=view.athlete, team=view.team, period=view.signals.period,
                             t_ms=view.delivered_ms, chosen=menu['choice'],
                             options=[dict(label=opt[0], owner=opt[1], value=opt[2], scale=scale)
                                      for opt, scale in zip(options, scales, strict=True)]))
        return intent, record

    while not driver.final:
        driver.advance(select=observe)
    result = driver.result()
    return {key: result[key] for key in ('score', 'trace_hash', 'state_hash', 'config_digest',
                                         'status', 'invariants')} | dict(game=game, config=config, menus=rows)


def summary(rows):
    offered, selected = defaultdict(list), Counter()
    for row in rows:
        selected[row['chosen']] += 1
        for option in row['options']:
            offered[option['label']].append(option['value'])
    return {label: dict(chosen=selected[label], offered=len(values), median=median(values))
            for label, values in sorted(offered.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config')
    parser.add_argument('game_id', choices=[game['id'] for game in schedule()])
    parser.add_argument('out', type=Path)
    parser.add_argument('--require-points', type=int, default=0, metavar='MIN_DECISIONS')
    args = parser.parse_args()
    game = next(game for game in schedule() if game['id'] == args.game_id)
    result = play(args.config, game, require_points=bool(args.require_points))
    rows = result['menus']
    if len(rows) < args.require_points:
        raise AssertionError(f'{len(rows)} carrier menus, expected at least {args.require_points}')
    raw = json.dumps(result, sort_keys=True, separators=(',', ':')).encode()
    args.out.write_bytes(gzip.compress(raw, mtime=0))
    print(json.dumps(dict(game=game['id'], decisions=len(rows), labels=summary(rows)), sort_keys=True))


if __name__ == '__main__':
    main()
