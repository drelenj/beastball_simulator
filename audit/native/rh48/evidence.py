"""Raw read-handoff events and reproducible two-game replay checks."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path

from native.read_handoff import PASSING_SHARE, STRIDE_SHARE


def collect(events):
    screens = {row['data']['intent_id'] for row in events
               if row['event'] == 'read_handoff_support' and row['data']['screen']
               and row['data']['selected'] == row['data']['issued_kind'] == 'block'}
    names = {'handoff_start', 'handoff_complete', 'handoff_fumble',
             'read_handoff_decision', 'read_handoff_support'}
    return [dict(event=row['event'], live_ms=row['live_ms'], t_ms=row['t_ms'], **row['data'])
            for row in events if row['event'] in names or (
                row['event'] in ('foul', 'block_engaged') and row['data'].get('intent_id') in screens)]


def read(directory, game):
    row = json.loads(gzip.decompress((directory/'games'/f'{game}.json.gz').read_bytes()))
    if row['status'] != 'final' or row['invariants'] != 'passed':
        raise ValueError(f'{game}: incomplete game')
    return row


def identity(game):
    return {key: game[key] for key in ('score', 'trace_hash', 'state_hash', 'config_digest', 'workbook_sha256')}


def tally(rows):
    outcomes = {r['command_id']: r['event'] for r in rows
                if r['event'] in ('handoff_complete', 'handoff_fumble')}
    counts = Counter()
    for row in rows:
        event = row['event']
        if event == 'handoff_start':
            counts['handoff_starts'] += 1
            stride = (row['receiver_speed_share'] >= STRIDE_SHARE
                      and row['receiver_forward_mps'] > 0
                      and row['relative_past_mps'] >= PASSING_SHARE*row['receiver_top_speed'])
            counts['starts_in_stride'] += int(stride)
            counts['scripted_starts'] += int(row['scripted'])
            outcome = outcomes.get(row['command_id'], 'not_completed')
            counts[outcome] += 1
            if outcome == 'handoff_complete':
                counts['complete_in_stride'] += int(stride)
        elif event == 'read_handoff_decision':
            counts['choice_'+row['choice']] += 1
        elif event == 'read_handoff_support':
            counts['run_by'] += int(row['selected'] == 'run_by')
            if row['screen']:
                counts['screen_offered'] += 1
                if row['selected'] == 'block':
                    counts['screen_selected'] += 1
                    counts['screen_admitted'] += int(row['issued_kind'] == 'block'
                                                     and row['admission'] == 'accepted')
        elif event == 'block_engaged':
            counts['screen_engaged'] += 1
        elif event == 'foul':
            counts['screen_fouls'] += 1
    return dict(sorted(counts.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('one', type=Path)
    parser.add_argument('four', type=Path)
    args = parser.parse_args()
    result = {}
    for game in ('ga-s01', 'ga-s02'):
        one, four = read(args.one, game), read(args.four, game)
        assert identity(one) == identity(four), game
        assert one['read_handoff'] == four['read_handoff'], game
        result[game] = dict(identity=identity(one), counts=tally(one['read_handoff']))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
