"""Compare the two selected-game soak lanes and print preflight references."""
import argparse
import gzip
import json
from pathlib import Path

from audit.native.soak.run import DEFAULT_CONFIG, preflight_reference, BOOK

FIELDS = ('score', 'trace_hash', 'state_hash', 'config_digest', 'workbook_sha256')


def read(directory, game):
    row = json.loads(gzip.decompress((directory / 'games' / f'{game}.json.gz').read_bytes()))
    if row['status'] != 'final' or row['invariants'] != 'passed':
        raise ValueError(f'unfinished verification game {directory}/{game}')
    return row


def identity(row):
    return {key: row[key] for key in FIELDS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    out = args.out
    base = read(out / 'baseline', 'ga-s01')
    expected = preflight_reference(DEFAULT_CONFIG, BOOK)
    assert identity(base) == expected
    assert 'value_moments' in base, 'observer disabled in the baseline comparison'
    print('FINAL3_K10 with value moments:', json.dumps(identity(base), sort_keys=True))
    for game in ('ga-s01', 'ga-s02'):
        single = read(out / 'single', game)
        multi = read(out / 'multi', game)
        assert identity(single) == identity(multi), f'lane identity failed for {game}'
        print(f'VALUE lane identity {game}:', json.dumps(identity(single), sort_keys=True))
    references = {name: identity(read(out / source, 'ga-s01')) for name, source in
                  [('FINAL3_K10_V1', 'v1'), ('FINAL3_K10_V1SL', 'single')]}
    (out / 'identities.json').write_text(json.dumps(references, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
