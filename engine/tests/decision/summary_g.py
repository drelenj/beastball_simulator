"""Join the three CX-6G builds using the CX-6D episode definition."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

from live_report import rows, incidents, save, k1
from catch_report import passing


def summarize(paths, output):
    output.mkdir(parents=True, exist_ok=True)
    tables = defaultdict(list)
    for p, label in zip(paths, ['CX-6F','filter','CX-6G'], strict=True):
        passing(p,label,tables)
        for r in rows(p,'live_catch'):
            tables['catch'].append(dict(sample=label,**r))
        shots, passes = rows(p,'shots'), rows(p,'passes')
        plays = rows(p,'plays')
        dive = Counter(r['seed'] for r in rows(p,'dives'))
        lunges = Counter(r['seed'] for r in rows(p,'lunges')) if label=='CX-6G' else Counter()
        events = list(incidents(p,label))
        for st in ['standing','airborne','diving','prone','falling']:
            g = [r for r in events if r['state']==st]
            friends = sum(int(r['team']) for r in g)
            tables['heads_by_state'].append(dict(sample=label,state=st,teammates=friends,opponents=len(g)-friends,
                                                flagrant=sum(int(r['flagrant']) for r in g)))
        for seed in ['all',*(r['seed'] for r in plays)]:
            def group(data):
                return [r for r in data if seed in ('all',r['seed'])]
            attempts=group(shots)
            def saved(k):
                return sum(r['keeper_contact']==k and r['outcome']!='goal' for r in attempts)
            arc=Counter(r['arc'] for r in group(rows(p,'launches')) if r['kind']=='shot')
            n=len(group(plays))
            tables['D10'].append(dict(sample=label,seed=seed,n=n,shots=len(attempts),
                direct=arc['0'],high=arc['1'],bounce=arc['2'],goals=sum(r['outcome']=='goal' for r in attempts),
                hand=saved('hand'),body=saved('body'),save_rate=(saved('hand')+saved('body'))/len(attempts) if attempts else '',
                passes=len(group(passes)),complete=sum(r['outcome'].startswith('A:') for r in group(passes)),
                carries=sum(r['type']=='tackle' for r in group(rows(p,'predictions'))),
                tackles=sum(r['end']=='tackle' for r in group(plays)),heads=len(group(events)),
                dives_per_play=sum(dive[r['seed']] for r in group(plays))/n,
                lunges_per_play=sum(lunges[r['seed']] for r in group(plays))/n))
        maps=defaultdict(list)
        k1(p,maps)
        for key,data in maps.items():
            tables['K1_'+key].extend(dict(sample=label,**r) for r in data)
    for name,data in tables.items():
        if name not in ('P1_m_route_away_warn_catching',) and data:
            save(output,name,data)
    for name in ['motor','forms','precision','lunges','drives','drive_heads','marginal']:
        source = paths[-1] / (name + ".csv")
        (output / source.name).write_text(source.read_text())


if __name__=='__main__':
    summarize(list(map(Path,sys.argv[1:-1])),Path(sys.argv[-1]))
