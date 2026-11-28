"""Freeze which experiments passed the decision rule. Never count an unfinished game."""
import argparse
import gzip
import json

from .decisions import evaluate
from .run import HERE


def results():
    schedule = {g['id']: g for g in json.loads((HERE / 'schedule.json').read_text())}
    rows = {}
    for path in sorted((HERE / 'raw').glob('*.json.gz')):
        r = json.loads(gzip.decompress(path.read_bytes()))
        gid = r.get('id', r.get('game_id'))
        if gid not in schedule or r['arm'] in ('FINAL', 'REPEAT'):
            continue
        assert r['status'] == 'final' and r['invariants'] == 'passed' and r['restart_completion_ratio'] == 1.
        assert r['teams'] == schedule[gid]['teams'] and r['seed'] == schedule[gid]['seed']
        rows[r['arm'], gid] = r
    return evaluate(rows, schedule)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    kept, decisions = results()
    for filename, data in [('kept.json', kept), ('decisions.json', decisions)]:
        dest = HERE / filename
        serialized = json.dumps(data, indent=2) + '\n'
        if args.check:
            assert dest.read_text() == serialized, dest
        else:
            dest.write_text(serialized)
