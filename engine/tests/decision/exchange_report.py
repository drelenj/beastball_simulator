"""CX-6E observer joins. Run at repository root, see exchange_replay.sh."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import sys

from live_report import rows, replay, save, k1


def pass_grid(raw, label, tables):
    assert len(raw) == 4704
    for dims in [('warn',), ('route', 'warn'), ('route','m','away','warn'),
                 ('passing','catching','warn')]:
        groups = defaultdict(list)
        for x in raw:
            groups[tuple(x[k] for k in dims)].append(x)
        for key, group in groups.items():
            stats = dict(sample=label, **dict(zip(dims,key)), n=len(group))
            for k in ('heard','seen','meet','complete'):
                stats[k] = sum(int(r[k]) for r in group)
            stats['ready'] = sum(int(r['margin_ms']) >= 0 for r in group)
            stats['gap_median'] = median(float(r['gap']) for r in group)
            stats['gap_mean'] = mean(float(r['gap']) for r in group)
            stats['margin_median_ms'] = median(int(r['margin_ms']) for r in group)
            stats['ball_error_median'] = median(float(r['ball_gap']) for r in group)
            tables['P1_'+'_'.join(dims)].append(stats)


def evidence(p, label, tables, misses):
    replay(p,label,tables)
    for name in ('controls','grounds','leads','errors'):
        for x in rows(p,name):
            if name=='grounds':
                for k in ('site','z','vz','tilt'):
                    x.setdefault(k,'')
            if name=='errors':
                for k in ('filtered_position','filtered_velocity','filtered_arrival'):
                    x.setdefault(k,'')
            tables[name].append(dict(sample=label,**x))
    for r in tables['pass_audit']:
        if r['sample']!=label:
            continue
        lead, = [x for x in tables['leads'] if x['sample']==label and
                 x['seed']==r['seed'] and x['release']==r['release_ms']]
        assert lead['receiver']==r['target']
        rel=int(r['release_ms'])
        for k in ('decision','signal','delivery'):
            r[k+'_rel_ms'] = int(lead[k])-rel if lead[k]!='-1' else ''
        r['current_call'] = int(lead['signal'])>=int(lead['decision'])
        r['fresh_arrival'] = r['current_call'] and int(lead['delivery'])>=int(lead['signal']) and int(lead['delivery'])<rel
    for r in tables['matched']:
        if r['sample']!=label:
            continue
        hits=[x for x in tables['grounds'] if x['sample']==label and x['seed']==r['seed']]
        for cause in ('dive','fall','other'):
            r[cause] = sum(x['cause']==cause for x in hits)
        r['credited'] = sum(int(x['credited']) for x in hits)
        r['groundings'] = len(hits)
    shots=rows(p,'shots')
    for kind in ('body','hand'):
        tables['summary'][-1][kind+'_saves']=sum(x['keeper_contact']==kind and x['outcome']!='goal' for x in shots)
    controls=rows(p,'controls')
    assert len(controls)==5*len(shots)
    for population in (['all','original_26'] if label=='baseline' else ['all']):
        selected=[x for x in controls if population=='all' or x['seed'] in misses]
        for key in ('issued','exact_integrator','exact_ball','instant_aim','either_hand'):
            g=[x for x in selected if x['stage']==key]
            if population!='all':
                assert len(g)==26
            tables['replay_totals'].append(dict(sample=label,group=population,stage=key,n=len(g),
                touches=sum(int(x['hand']) for x in g),stops=sum(int(x['stop']) for x in g)))
        data=[x for x in rows(p,'errors') if population=='all' or x['seed'] in misses]
        for k in list(data[0])[4:]:
            tables['residuals'].append(dict(sample=label,group=population,measure=k,n=len(data),
                median=median(float(x[k]) for x in data)))


if __name__=='__main__':
    before,step,warning,initial,single,final,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    tables=defaultdict(list)
    misses={x['seed'] for x in rows(out.parent/'cx6d','shot_audit') if x['sample']=='combined'
            and x['stage']=='forecast_or_target' and x['reachable']=='1'}
    for directory,label in zip((before,step,warning,single,final),('baseline','rise','warning','single','combined')):
        evidence(directory,label,tables,misses)
    for p,label in [(initial,'before_continuation'),(final,'combined')]:
        pass_grid(rows(p,'P1'),label,tables)
    k1(final,tables)
    for name, data in tables.items():
        save(out,name,data)
