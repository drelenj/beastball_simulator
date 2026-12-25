"""Measure direction errors between consecutive running plants, split by play."""
import csv
import math
import statistics as st
import sys
from pathlib import Path


def rows(table):
    for path in sorted((Path(sys.argv[1]) / 'real').glob('*/' + table + '.csv')):
        with path.open() as stream:
            yield from csv.DictReader(stream)


def wrap(a):
    return math.remainder(a, 2 * math.pi)


release = {}
for row in rows('thrown'):
    release.setdefault(row['seed'], int(row['ms']))

last = {}
bank = []
for row in rows('plants'):
    key = seed, actor = row['seed'], row['id']
    old = last.get(key)
    last[key] = row
    if not old or int(row['index']) != int(old['index']) + 1:
        continue
    # Ignore interruptions and gaps between running bouts.
    if abs(int(row['ms']) - int(old['ms']) - int(old['period'])) > 1:
        continue
    h = float(old['heading'])
    route = actor in ('A:00', 'A:02') and int(row['ms']) < release.get(seed, math.inf)
    bank.append((int(seed) >= 105600000, int(old['look']), route,
                 wrap(float(old['shoulder']) - h), wrap(float(row['heading']) - h)))

output = csv.writer(sys.stdout, lineterminator='\n')
output.writerow('sample gaze_ball train test independent_weight slope velocity_deg shoulder_deg blend_deg'.split())
for sample in ('all', 'prethrow_receivers'):
    for gaze in (0, 1):
        train, test = ([(x, y) for held, look, route, x, y in bank
                        if look == gaze and held == fold and (sample == 'all' or route)]
                       for fold in (False, True))
        velocity = st.mean(y*y for x, y in train)
        shoulder = st.mean(wrap(y-x)**2 for x, y in train)
        slope = sum(x*y for x, y in train) / sum(x*x for x, y in train)
        def rms(w):
            return math.degrees(math.sqrt(st.mean(wrap(y-w*x)**2 for x, y in test)))
        output.writerow([sample, gaze, len(train), len(test), velocity/(velocity+shoulder),
                         slope, rms(0), rms(1), rms(min(1, max(0, slope)))])
