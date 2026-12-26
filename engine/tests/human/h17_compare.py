"""Compare delivered CTest artifacts to the archived local grid without hiding differences."""
import csv
import gzip
import sys
from collections import Counter
from pathlib import Path

out = Path('audit/native/cx/h17')
root = Path(sys.argv[1])
with (out / (sys.argv[2] + '.csv')).open('w') as dest:
    w = csv.writer(dest, lineterminator='\n')
    w.writerow(['family', 'csv_line', 'exact', 'seed', 'local', 'runner', 'local_gap', 'runner_gap'])
    for name in ('space', 'maps', 'pickup', 'jump', 'spots'):
        a, b = Counter(), Counter()
        with gzip.open(out / (name + '.csv.gz'), 'rt') as old, (root / (name + '.csv')).open() as new:
            for i, (x, y) in enumerate(zip(csv.DictReader(old), csv.DictReader(new), strict=True), 2):
                flag = x.get('exact', x.get('perfect'))
                for field in list(x)[:list(x).index('result')]:
                    if x[field] != y[field]:
                        assert abs(float(x[field]) - float(y[field])) < 1e-10
                if x['result'] != y['result']:
                    w.writerow([name, i, flag, x['seed'], x['result'], y['result'],
                                x.get('gap', x.get('error')), y.get('gap', y.get('error'))])
                a[flag, x['result']] += 1
                b[flag, y['result']] += 1
        print(name, 'local excess', a-b, 'runner excess', b-a)
