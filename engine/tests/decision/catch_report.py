"""Reduce the paired CX-6F motor, catch and dive observations from the replay script."""
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path
from statistics import median, mean
import sys

from exchange_report import evidence
from live_report import families, rows, save, k1


def passing(path, label, tables):
    grid = rows(path, 'P1')
    detail = rows(path, 'P1_catch')
    assert len(grid) == len(detail) == 4704
    for x, y in zip(grid, detail, strict=True):
        assert (x["seed"], x["warn"]) == (y["seed"], y["warn"])
        x.update(y)
    if label == '6F':
        tables['P1_breakdown'] = grid
    for dims in ((), ('warn',), ('m',), ('route', 'warn'), ('catching',), ('away',),
                 ('m','route','away','warn','catching')):
        groups = defaultdict(list)
        for x in grid:
            groups[tuple(x[d] for d in dims)].append(x)
        for key, g in groups.items():
            def count(col):
                return sum(int(r[col]) for r in g)

            def med(col):
                return median(float(r[col]) for r in g)

            result = dict(sample=label, **dict(zip(dims, key)), n=len(g), heard=count('heard'),
                          seen=count('seen'), meet=count('meet'), active=count('active'),
                          set=count('set'), sighted_set=sum(r['set']==r['sighted']=='1' for r in g),
                          median_margin_ms=med('margin_ms'), median_relative=med('relative_mps'),
                          median_palm_gap=median(max(float(r['left_m']),float(r['right_m'])) for r in g),
                          first_hand=sum(r['first']=='hand' for r in g),
                          first_body=sum(r['first']=='body' for r in g) if label in ('6F','rigid','CX-6F','filter','CX-6G') else '',
                          complete=count('complete'), rate=count('complete')/len(g))
            tables['P1_' + ('_'.join(dims) if dims else 'stages')].append(result)


def calibration(data):
    assert len(data) == 112
    for speed in ['all', *map(str,range(15,51,5))]:
        for mode in ['both','0','1']:
            g = [r for r in data if r['moving'] in ('0','1') and
                 speed in ('all',r['relative_mps']) and mode in ('both',r['moving'])]
            n = sum(int(r['n']) for r in g)
            mu = sum(int(r['n'])*float(r['p']) for r in g)
            sd = sqrt(sum(int(r['n'])*float(r['p'])*(1-float(r['p'])) for r in g))
            y = sum(int(r['secure']) for r in g)
            yield dict(moving=mode,speed=speed,n=n,expected=mu/n,actual=y/n,se=sd/n,
                       z=(y-mu)/sd,verdict="PASS" if abs(y-mu)<=2*sd else "MISS",
                       cell_misses=sum(abs(float(x["z"]))>2 for x in g),cells=len(g))


def dives(path, label, tables):
    launches = rows(path,'dives')
    for x in launches:
        if label in ('6E','unpriced'):
            # Original pricing exposed only an aggregate collision loss.
            x['fall']=x['foul']=''
        x['action'] = families[int(x['family'])].strip()
        x['other_action'] = families[int(x['alternative'])].strip() if x['alternative']!='-1' else ''
        x['contact']='none'
        x['delay_ms']=x['other']=x['source']=x['destination']=x['other_state']=''
    for hit in rows(path,'landings'):
        x = next(r for r in reversed(launches) if r['seed']==hit['seed'] and
                 r['id']==hit['id'] and int(r['ms'])<=int(hit['ms']))
        assert x['contact']=='none'
        x['contact']='teammate' if hit['teammate']=='1' else 'opponent'
        x['delay_ms']=int(hit['ms'])-int(x['ms'])
        for key in ('other','source','destination','other_state'):
            x[key]=hit[key]
    tables['dive_choices'].extend(dict(sample=label,**r) for r in launches)
    count = Counter(x['seed'] for x in launches)
    for row in tables['matched']:
        if row['sample']==label:
            row['launches']=count[row['seed']]
    for dims in ((), ('role','action','contest'), ('id',)):
        groups = defaultdict(list)
        for x in launches:
            groups[tuple(x[k] for k in dims)].append(x)
        for key, g in groups.items():
            costs = {k:mean(float(r[k]) for r in g) if g[0][k] else '' for k in
                     ('priced','perceived','recovery','collision','fall','foul','alternative_ep')}
            hit = Counter(x['contact'] for x in g)
            tables['dives_' + ('_'.join(dims) if dims else 'summary')].append(
                dict(sample=label,**dict(zip(dims,key)),n=len(g),per_play=len(g)/42,
                     teammate=hit['teammate'],opponent=hit['opponent'],no_body=hit['none'],
                     crowd_risk=sum(float(x['collision'])>0 for x in g),**costs))


def main(before, scheduled, hands, unpriced, rigid, final, out):
    out.mkdir(parents=True,exist_ok=True)
    tables=defaultdict(list)
    for path,label in ((before,'6E'),(scheduled,'schedule'),(hands,'palms'),(unpriced,'unpriced'),(rigid,'rigid'),(final,'6F')):
        if path!=unpriced:
            passing(path,label,tables)
        if path in (before,unpriced,rigid,final):
            evidence(path,label,tables,set())
            dives(path,label,tables)
            tables['live_catch'].extend(dict(sample=label,**r) for r in rows(path,'live_catch'))
    k1(final,tables)
    data=rows(final,'ccatch')
    tables['ccatch']=data
    tables['conditional']=list(calibration(data))
    for key,data in tables.items():
        if key not in ('routes','strike_context','responses') and data:
            save(out,key,data)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
