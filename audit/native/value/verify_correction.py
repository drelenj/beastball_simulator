"""Check the two-game correction sample and reproduce its per-label table."""
import argparse
import gzip
import json
from pathlib import Path

from audit.native.soak.run import BOOK, preflight_reference
from audit.native.value.menus import summary
from audit.native.value.verify import FIELDS, identity, read


def verify(root):
    base = read(root / 'baseline', 'ga-s01')
    assert identity(base) == preflight_reference('FINAL3_K10', BOOK)
    print('FINAL3_K10:', json.dumps(identity(base), sort_keys=True))
    first = read(root / 'v1', 'ga-s01')
    references = {'FINAL3_K10_V1': identity(first)}
    samples = {}
    count = 0
    for game in ('ga-s01', 'ga-s02'):
        one = json.loads(gzip.decompress((root / 'single' / f'{game}.json.gz').read_bytes()))
        four = read(root / 'multi', game)
        assert one['status'] == 'final' and one['invariants'] == 'passed'
        assert all(one[key] == four[key] for key in FIELDS if key != 'workbook_sha256')
        rows = one['menus']
        assert all(option['scale'] == 'points' for row in rows for option in row['options'])
        count += len(rows)
        samples[game] = dict(decisions=len(rows), labels=summary(rows), identity=identity(four))
        print(f'one vs four lanes {game}:', json.dumps(identity(four), sort_keys=True))
    assert count >= 2000
    references['FINAL3_K10_V1SL'] = samples['ga-s01']['identity']
    (root / 'identities.json').write_text(json.dumps(references, indent=2, sort_keys=True) + '\n')
    (root / 'labels.json').write_text(json.dumps(samples, indent=2, sort_keys=True) + '\n')
    labels = sorted({label for item in samples.values() for label in item['labels']})
    print(f'\n{count} carrier menus with points provenance\n')
    print('| Label | Seed 1 chosen | Seed 1 median | Seed 2 chosen | Seed 2 median |')
    print('| --- | ---: | ---: | ---: | ---: |')
    for label in labels:
        columns = []
        for game in ('ga-s01', 'ga-s02'):
            row = samples[game]['labels'].get(label)
            columns.append(f"{row['chosen']} | {row['median']:.6f}" if row else '0 | —')
        print(f'| `{label}` | {" | ".join(columns)} |')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    verify(args.root)


if __name__ == '__main__':
    main()
