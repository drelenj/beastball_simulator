"""Map the archived RB-3.51 seed to net EP and fit contact response curves."""
import csv
import gzip
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path
from collections import defaultdict

audit = Path('audit/native')
base = audit / 'atlas51'
root = audit / 'cx/decisions'
seed = (base / 'epv.json').read_bytes()
assert hashlib.sha256(seed).hexdigest() == '8d8acae60eab1946eec538d1a287f1ad7276a11062b225787b59a2a7079e0ee9'
doc = json.loads(seed)
assert doc['schema'] == 'beastball-epv/1' and doc['games'] == 210


def key(row):
    j, _, phase, x, y, count, clock, _ = row
    return f'{phase}:{count}:{int(clock > 10000)}:{int(y >= 15)+int(y >= 30)}:{min(19, int(x//5))}'


def public_table():
    # Each source possession votes at most once in each state.
    follow = defaultdict(list)
    games = json.loads((base / 'source.json').read_text())
    for g in games:
        with gzip.open(base / 'states' / (g['game_id']+'.gz')) as f:
            rows = json.load(f)
        start = {}
        for row in rows:
            start.setdefault(row[0], key(row))
        for j,k in sorted({(r[0], key(r)) for r in rows}):
            if j+1 in start:
                follow[k].append(doc['rows'][start[j+1]][3])
    assert len(games)==210
    pool = statistics.mean(x for values in follow.values() for x in values)
    phases = ['live','scrim','snap40','toss']
    data=['cx-ep/1 '+hashlib.sha256(seed).hexdigest()]
    for k,(_,_,_,gross) in sorted(doc['rows'].items()):
        phase,*indices=k.split(':')
        w=doc['priors'][phase]['weight']
        following=(sum(follow[k])+w*pool)/(len(follow[k])+w)
        data.append(' '.join([str(phases.index(phase)),*indices,str(gross),str(gross-following)]))
    print('source cells, next states, pooled return', len(data)-1,sum(map(len,follow.values())),pool)
    return '\n'.join(data)+'\n'


def tackle_grid():
    # Alternate matched body pairs by total mass. Keep both sides of an
    # oblique approach and both carrier strengths together to avoid leakage.
    cells = defaultdict(list)
    techniques=['drive','contain_drive','wrap']
    for row in csv.DictReader((root/'perf/tackle.csv').open()):
        assert row['grip_ms']=='0'
        key = (float(row['speed']),abs(int(row['angle'])),float(row['strength']),techniques.index(row['technique']))
        cells[key].append(row)
    table=[]
    held=[]
    for key, group in sorted(cells.items()):
        def body(r):
            return float(r['holder_kg']),float(r['carrier_kg'])
        bodies=sorted(set(map(body,group)),key=lambda b:(sum(b),b))
        train=[int(r['tackle']) for r in group if body(r) in bodies[::2]]
        test=[int(r['tackle']) for r in group if body(r) in bodies[1::2]]
        assert len(train)==len(test)
        p=statistics.mean(train)
        table.append(' '.join(map(str,(*key,p))))
        held.extend((key[0],p,y) for y in test)
    assert len(held)>=500
    save(Path('engine/rules/tackle-v1.txt'),'\n'.join(table)+'\n')
    return held


def fit():
    # One-dimensional monotone response to normalized challenge. Train on
    # alternating rows within each original deterministic sweep, test other rows.
    def rows(name):
        return list(csv.DictReader((audit/'cx/contact'/f'{name}.csv').open()))
    grids = {
      'fall': [(float(r['distance_m'])/float(r['reachable_m']),int(r['falls'])) for r in rows('balance')],
      'escape': [(float(r['force'])/float(r['capacity']),int(r['escaped'])) for r in rows('escape')],
      'strip': [(float(r['applied_N'])/float(r['capacity_N']),int(r['loose'])) for r in rows('strip')],

    }
    stats=['grid,train,test,midpoint,width,mean_predicted,observed,brier,mae']
    params=[]
    checks=['type,x,p,actual']
    for name,pairs in grids.items():
        train,test=pairs[::2],pairs[1::2]
        # Midpoint of the empirical transition. Width reflects grid resolution.
        xs=sorted(set(x for x,y in train))
        grid=[(a+b)/2 for a,b in zip(xs,xs[1:])]
        mid=min(grid,key=lambda t:sum((x>t)!=y for x,y in train))
        width=min(abs(x-mid) for x in xs)
        if name=='tackle':
            mid,width=logistic(train)
        def prob(x):
            return 1/(1+math.exp(min(700,(mid-x)/width)))
        ps=[prob(x) for x,y in test]
        ys=[y for x,y in test]
        err=[p-y for p,y in zip(ps,ys)]
        checks.extend(f'{name},{x},{p},{y}' for (x,y),p in zip(test,ps))
        stats.append(','.join(map(str,[name,len(train),len(test),mid,width,statistics.mean(ps),statistics.mean(ys),statistics.mean(e*e for e in err),statistics.mean(map(abs,err))])))
        params.append(f'd_{name} d_{name}_width = {mid} {width} # CX-6 fitted contact/{dict(fall="balance").get(name,name)}.csv alternating rows')
    held=tackle_grid()
    err=[p-y for x,p,y in held]
    checks.extend(f'tackle,{x},{p},{y}' for x,p,y in held)
    stats.append(','.join(map(str,['tackle',len(held),len(held),'','',statistics.mean(p for x,p,y in held),statistics.mean(y for x,p,y in held),statistics.mean(e*e for e in err),statistics.mean(map(abs,err))])))
    save(root/'perf/holdout.csv','\n'.join(checks)+'\n')
    return '\n'.join(stats)+'\n','\n'.join(params)+'\n'


def save(path,text):
    if '--check' in sys.argv:
        assert path.read_text()==text, path
    else:
        path.write_bytes(text.encode())


if __name__=='__main__':
    save(Path('engine/rules/epv-v1.txt'),public_table())
    stats,params=fit()
    print(stats,params)
    save(root/'surrogate.csv',stats)
    path=Path('engine/rules/physical-v1.txt')
    save(path,path.read_text().split('# Fitted decision responses')[0]+'# Fitted decision responses\n'+params)
