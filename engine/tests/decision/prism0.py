"""Summarise PRISM 0 observer outputs. No engine or oracle access."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import sys


def read(root, name):
    with (root / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def table(root, name, header, values):
    with (root / (name + '.csv')).open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(header.split())
        out.writerows(values)


def summarize(root):
    summary, paths = [], []
    for population in ['P1', 'live', 'K1']:
        bins = defaultdict(list)
        for row in read(root, population + '_error'):
            bins[int(row['to_meet_ms']) // 100].append(float(row['error_m']))
        for key, samples in sorted(bins.items()):
            n = len(samples)
            paths.append([population, key * 100, n, median(samples), sorted(samples)[9 * n // 10]])
        if population == 'K1':
            continue
        data = read(root, population + '_arms')
        assert len(data) == 4 * len(read(root, 'passes' if population == 'live' else population))
        for arm in 'abcd':
            rows = [r for r in data if r['arm'] == arm]
            possible = [r for r in rows if int(r['reachable'])]
            measured = [r for r in possible if int(r['sighted'])]
            successes = sum(int(r['in_window']) for r in possible)
            def med(key):
                return median(float(r[key]) for r in measured) if measured else ''
            summary.append([population, arm, len(rows), len(possible), successes,
                            successes / len(possible) if possible else '', len(measured),
                            *map(med, ['belief_m', 'placement_m', 'slew_shortfall_m', 'gap_m'])])
    table(root, 'M1', 'sample arm n reachable inside share observed median_belief_m median_placement_m median_slew_m median_gap_m', summary)
    table(root, 'path_errors', 'sample lead_ms_lower n median_m p90_m', paths)
    for pop, arm, n, reachable, inside, *_ in summary:
        if arm == 'a':
            print('M1', pop, inside, '/', reachable)
            assert inside >= .95 * reachable and (reachable or pop == 'live')


if __name__ == '__main__':
    for folder in sys.argv[1:]:
        summarize(Path(folder))
