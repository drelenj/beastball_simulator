"""Fit VALUE contact and recovery probabilities from hash-matched training replays."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from math import hypot
from pathlib import Path

from audit.native.soak.run import match_inputs, schedule
from native.oracle.snapshot import Build
from native.possession_values import OUTCOME_SCHEMA

CONTACT_GAP_MS = 300
IDENTITY = ('score', 'trace_hash', 'state_hash', 'config_digest')
CLOSING = {'restart_awarded', 'period_end', 'match_complete', 'goal', 'boundary'}


def team(player):
    return player.split(':', 1)[0]


def replay(game, archived, path):
    cfg, rosters = match_inputs('FINAL3_K10', game['teams'])
    driver = Build(game['seed'], cfg, rosters).create(record=False)
    engine = driver.port.m.e
    first_ends = dict(engine.s.ends)
    ground_control = {}
    acquire = engine.acquire

    def observed_acquire(player, *args, **kwargs):
        ball = engine.s.ball
        was_loose = ball.mode == driver.port.types.BallMode.LOOSE
        start = len(engine.log)
        result = acquire(player, *args, **kwargs)
        if result and was_loose:
            for row in engine.log[start:]:
                if row['event'] == 'control' and row['data']['player'] == player:
                    ground_control[str(row['id'])] = row['ball'][:2]
                    break
        return result

    engine.acquire = observed_acquire
    driver.play()
    result = driver.result()
    expected = json.loads(gzip.decompress(archived.read_bytes()))
    identity = {key: result[key] for key in IDENTITY}
    if (result['status'] != 'final' or result['invariants'] != 'passed'
            or identity != {key: expected[key] for key in IDENTITY}):
        raise ValueError(f'training identity mismatch for {game["id"]}')
    record = dict(game_id=game['id'], identity=identity, first_ends=first_ends,
                  contacts=contacts(engine.log), loose=recoveries(engine.log, first_ends, ground_control))
    path.write_text(json.dumps(record, sort_keys=True, separators=(',', ':')) + '\n')
    return record


def contacts(events):
    """Merge opposing body hits and wraps into carrier-level contact episodes."""
    closed = []
    active = None
    holds = set()
    for row in events:
        kind, data, now = row['event'], row['data'], row['t_ms']
        if active is not None and not holds and now - active['last_ms'] > CONTACT_GAP_MS:
            closed.append(active)
            active = None
        carrier = data.get('target') if kind in ('c3_hold_start', 'hit_stick_contact') else None
        if kind == 'c3_collision':
            at = data['carrier']
            if at in (data['a'], data['b']):
                other = data['b'] if at == data['a'] else data['a']
                if team(at) != team(other):
                    carrier = at
        if carrier is not None:
            if active is not None and active['carrier'] != carrier:
                closed.append(active)
                active = None
                holds.clear()
            if active is None:
                active = dict(carrier=carrier, start_ms=now, last_ms=now, tackled=False)
            active['last_ms'] = now
            if kind == 'c3_hold_start':
                holds.add(data['actor'])
        if active is None:
            continue
        if kind == 'c3_hold_end' and data['target'] == active['carrier']:
            holds.discard(data['actor'])
            active['last_ms'] = now
        if kind == 'tackle_count' and data['target'] == active['carrier']:
            active['tackled'] = True
        if kind in CLOSING or kind in ('tackle_count', 'control', 'release', 'handoff_fumble', 'strip'):
            # The recipient's control also closes a successful handoff.
            closed.append(active)
            active = None
            holds.clear()
    if active is not None:
        closed.append(active)
    return closed


def recoveries(events, first_ends, ground_control):
    """Follow a deflected or grounded pass, or a failed handoff, to next control."""
    goals = {side: 100 - end for side, end in first_ends.items()}
    current = None
    rows = []
    for row in events:
        kind, data = row['event'], row['data']
        if kind == 'ends_exchanged':
            goals = {side: 100 - goal for side, goal in goals.items()}
        if kind == 'release' and data['kind'] == 'pass':
            current = dict(team=team(data['player']), start_ms=row['t_ms'], source='pass', spot=None)
        elif kind == 'handoff_fumble':
            current = dict(team=team(data['giver']), start_ms=row['t_ms'], source='handoff', spot=row['ball'][:2])
        elif current is not None:
            if current['spot'] is None and (kind == 'touch' or row['ball_mode'] == 'loose'):
                current['spot'] = row['ball'][:2]
            if kind == 'control':
                spot = current['spot'] or ground_control.get(str(row['id']))
                if spot is not None:
                    append_recovery(rows, current, spot, goals, team(data['player']), row['t_ms'])
                current = None
            elif kind in CLOSING or kind in ('release', 'restart_release', 'strip'):
                if current['spot'] is not None:
                    append_recovery(rows, current, current['spot'], goals, None, row['t_ms'])
                current = None
    return rows


def append_recovery(rows, current, spot, goals, recovered, now):
    x, y = spot
    rows.append(dict(current, spot=spot, recovered=recovered, end_ms=now,
                     distance_m=hypot(goals[current['team']] - x, y - 50.)))


def proportion(success, total):
    return dict(success=success, n=total, rate=success / total)


def fit(contact_records, loose_records):
    contact = [item for record in contact_records for item in record['contacts']]
    rows = [item for record in loose_records for item in record['loose']]
    totals, recovered = Counter(), Counter()
    by_source = defaultdict(Counter)
    for item in rows:
        band = int(item['distance_m'] // 10)
        same = item['recovered'] == item['team']
        totals[band] += 1
        recovered[band] += same
        by_source[item['source']][same] += 1
    return dict(schema=OUTCOME_SCHEMA,
                games=dict(contact=sorted(r['game_id'] for r in contact_records),
                           loose=sorted(r['game_id'] for r in loose_records)),
                contact=proportion(sum(row['tackled'] for row in contact), len(contact)),
                loose=dict(pooled=proportion(sum(recovered.values()), sum(totals.values())),
                           no_live_recovery=sum(row['recovered'] is None for row in rows),
                           by_source={key: proportion(n[True], n.total()) for key, n in by_source.items()},
                           bands={str(b): proportion(recovered[b], totals[b]) for b in sorted(totals)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('replay')
    run.add_argument('id')
    run.add_argument('archived', type=Path)
    run.add_argument('out', type=Path)
    table = sub.add_parser('fit')
    table.add_argument('out', type=Path)
    table.add_argument('--contact', type=Path, nargs='+', required=True)
    table.add_argument('--loose', type=Path, nargs='+', required=True)
    args = parser.parse_args()
    if args.command == 'replay':
        game = next(g for g in schedule() if g['id'] == args.id)
        result = replay(game, args.archived, args.out)
        print(json.dumps(dict(id=args.id, identity=result['identity'], contacts=len(result['contacts']),
                              loose=len(result['loose'])), sort_keys=True))
    else:
        record = fit([json.loads(p.read_text()) for p in args.contact],
                     [json.loads(p.read_text()) for p in args.loose])
        args.out.write_text(json.dumps(record, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
