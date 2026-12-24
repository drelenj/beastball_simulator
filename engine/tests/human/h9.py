"""Read disjoint CX-H9 trial groups. All observer labels are post-play only."""
import csv
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean,stdev
import sys

def rows(d, name):
    with (d/(name+'.csv')).open() as f:
        yield from csv.DictReader(f)

def samples(root,tag,task,stem):
    for d in sorted(root.glob('results-*/'+tag+'/'+task+'/'+stem+'[0-9]*')):
        if not d.is_dir():continue
        games={r['seed']:r for r in rows(d,'plays')}
        for table in ('leads','thrown','path','paired','live_catch','sighting'):
            for r in rows(d,table):
                games[r['seed']][table]=r
        for r in rows(d,'routes'):
            g=games[r['seed']]
            if 'leads' in g and g['leads']['receiver']==r['id']:
                g.setdefault('motion',[]).append(r)
        for g in games.values():
            g['ok']=int(g['end']=='target')
            g['untouched']=g['end']=='loose' and g.get('path',{}).get('first')=='none'
            if 'leads' in g:
                lead=g['leads']
                track=g.get('motion',[])
                live=[r for r in track if int(r['ms'])>=int(lead['release'])]
                g['respond']=any(r['choice']=='21' and r['active']=='1' for r in live)
                g['avoid']=bool(live and int(live[-1]['avoid_ms'])>int(live[0]['avoid_ms']))
                g['knew']=int(lead['delivery'])>=0 or float(g['paired']['first_ms'])>=0
            yield g

def fit(root):
    sets=defaultdict(list)
    for g in samples(root,'H9','fit*','train*'):
        if 'leads' in g:
            sets[g['leads']['route']].append(g)
    for key,a in sorted(sets.items()):
        print(key,len(a),sum(g['respond'] for g in a),mean(g['respond'] for g in a),sum(g['ok'] for g in a))
    print(Counter((r['deep'],r['tackle'],r['strip']) for d in root.glob('results-*/H9/fit*/training*/plays.csv') for r in rows(d.parent,'spells')))

if __name__=='__main__':
    fit(Path(sys.argv[1]))
