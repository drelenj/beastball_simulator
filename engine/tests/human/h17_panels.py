"""Render the archived H17 grids and trace the inherited exact regressions."""
import csv
import gzip
from collections import Counter, defaultdict
from pathlib import Path

root = Path('audit/native/cx/h17')


def rows(path):
    with gzip.open(root / path, 'rt') as f:
        yield from csv.DictReader(f)


def compare():
    banks = [rows(p + 'maps.csv.gz') for p in ('../h16b/', '../h16b/lead/', '')]
    with (root / 'inherited.csv').open('w') as file:
        w = csv.writer(file, lineterminator='\n')
        fields = 'map form motion z_or_gait side speed leg phase rating value'.split()
        w.writerow(['row', *fields, 'H16B', 'H16B_final', 'H17'])
        counts = Counter()
        for i, triple in enumerate(zip(*banks, strict=True), 1):
            a, b, c = triple
            if a['perfect'] != '1' or (a['map'], a['form']) not in {
                ('pickup', 'dive'), ('bounce', 'stoop')
            }:
                continue
            assert all(a[k] == b[k] == c[k] for k in fields)
            results = [r['result'] for r in triple]
            if len(set(results)) > 1:
                w.writerow([i, *[a[k] for k in fields], *results])
                counts[a['form'], a['motion'], a['speed'], a['leg'], a['phase'], *results] += 1
        for row, n in counts.items():
            print(*row, n)


def render(kind):
    data = defaultdict(list)
    for r in rows('space.csv.gz'):
        if r['tenths'] == '7' and r['map'] == kind:
            data[r['entry'], r['form'], int(r['time_ms']), float(r['side']),
                 float(r['height']), int(r['exact'])].append(r['result'])
    save = kind == 'save'
    groups = [('stand', f) for f in ('stand', 'dip', 'step', 'low', 'high')] if save else [
        (e, f) for e in ('stand', 'run') for f in ('step', 'lunge', 'jump')]
    width = 1152
    height = 188 + 144 * len(groups)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           '<rect width="100%" height="100%" fill="#f7f8f4"/>',
           '<g font-family="sans-serif" fill="#172b37">']

    def text(x, y, words, size=13, weight=400, align='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{align}">{words}</text>')

    title = 'Keeper     /     Prescribed saves' if save else 'Receiver     /     Reach from the start of the action'
    text(25, 36, title, 24, 700)
    text(25, 60, 'Rating 0.7      •      Horizontal offset and height in metres      •      Each dot is one secured ball in four normal trials')
    colors = {'secured': '#007967', 'too_fast': '#8d3f73', 'hand_edge': '#b44d28',
              'body': '#b44d28', 'outside_reach': '#647688', 'too_late': '#c2c9cd',
              'late_response': '#c2c9cd'}
    text(25, 93, 'Exact result', 14, 700)
    for i, (label, key) in enumerate([('Secured', 'secured'), ('Too late', 'too_late'),
                                      ('Outside reach', 'outside_reach'), ('Body or hand edge', 'body'),
                                      ('Above capacity', 'too_fast')]):
        x = 196 + 182 * i
        out.append(f'<rect x="{x}" y="81" width="14" height="14" rx="3" fill="{colors[key]}"/>')
        text(x + 22, 93, label)
    for col, t in enumerate((250, 450, 750, 1200)):
        x = 204 + col * 239
        text(x + 104, 132, f'{t} ms', 17, 700, 'middle')
        for row, (e, f) in enumerate(groups):
            y = 152 + 144 * row
            keys = [k for k in data if k[:3] == (e, f, t)]
            zs = sorted({k[4] for k in keys}, reverse=True)
            sides = sorted({k[3] for k in keys})
            if not col:
                label = {'high': 'High dive', 'low': 'Low dive'}.get(f, f.title())
                text(25, y + 43, label, 17, 700)
                text(25, y + 64, 'From rest' if e == 'stand' else 'On the run')
                for j, z in enumerate(zs):
                    text(x - 14, y + (j+.5)*100/len(zs) + 4, f'{z:.2f}', 12, 400, 'end')
            for i, side in enumerate(sides):
                w = 207 / len(sides)
                left = x + i*w
                text(left + w/2, y + 116, f'{side:g}', 10, 400, 'middle')
                for j, z in enumerate(zs):
                    key = (e, f, t, side, z)
                    if (*key, 1) not in data:
                        continue
                    result, = data[*key, 1]
                    hit = data[*key, 0].count('secured')
                    h = 100 / len(zs)
                    top = y + j*h
                    out.append(f'<rect x="{left}" y="{top}" width="{w-2}" height="{h-2}" '
                               f'rx="2" fill="{colors[result]}"><title>{result} • {hit}/4</title></rect>')
                    for n in range(hit):
                        out.append(f'<circle cx="{left + w/2 -1 + (n-(hit-1)/2)*4}" '
                                   f'cy="{top+h/2-1}" r="1.45" fill="white"/>')
    text(25, height-20, 'Discrete samples, equally spaced for legibility. Blank cells are outside the goal.' if save else
         'Discrete samples, equally spaced for legibility. Lunges were tested only at 1.55 m.')
    (root / f'{kind}.svg').write_text('\n'.join(out + ['</g></svg>']) + '\n')


if __name__ == '__main__':
    compare()
    for grid in ('save', 'space'):
        render(grid)


def contacts():
    buckets = defaultdict(Counter)
    for r in rows('space.csv.gz'):
        if r['map'] != 'save':
            continue
        k = tuple(r[f] for f in ('exact', 'form', 'time_ms', 'rating', 'tenths'))
        b = buckets[k]
        b['n'] += 1
        b[r['result']] += 1
        if r['result'] in ('secured', 'too_fast', 'capacity_draw'):
            b['palm'] += 1
    with (root / 'keeper_contacts.csv').open('w') as file:
        w = csv.writer(file, lineterminator='\n')
        names = 'n palm secured too_fast capacity_draw hand_edge body late_response too_late outside_reach palm_side not_sighted'.split()
        w.writerow(['exact', 'form', 'time_ms', 'rating', 'tenths', *names])
        for k, b in sorted(buckets.items()):
            assert b['n'] == sum(b[x] for x in names[2:])
            w.writerow([*k, *[b[x] for x in names]])


if __name__ == '__main__':
    contacts()
