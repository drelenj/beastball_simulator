"""Build tables from local files only. Run as a module from repository root."""
from collections import Counter, defaultdict
import gzip
import json
from math import dist, sqrt
from statistics import mean, stdev
from .replay import ROOT, OLD, read, old, CARDS
from audit.native.atlas50c.diagnose import q, table, counts


def games(path,number):
    return [read(path/f'games/ga-s0{i}.json.gz') for i in range(1,number+1)]


def rate(a,b):
    return f'{a}/{b} ({a/b:.1%})' if b else '—'


def se(rows):
    if len(rows)<2:
        return '—'
    return f'{mean(rows):.3f} ± {stdev(rows)/sqrt(len(rows)):.3f}'


def decisions(rows):
    out=defaultdict(list)
    for row in rows:
        d=row['decision']
        d['gates']=[]
        for branch,target in old(row):
            failed=[]
            if row['late']:
                failed.append('late')
            if row['pressured']:
                failed.append('pressure')
            if target in d['frozen']:
                failed.append('frozen')
            if isinstance(target,str) and target!='give':
                if target not in row['seen']:
                    failed.append('unseen')
                else:
                    gap=dist(row['seen'][target][:2],row['seen'][row['role']][:2])
                    if gap<3:
                        failed.append('short')
                    if gap>30:
                        failed.append('long')
            d['gates'].append(dict(branch=branch,action=target,failed=failed))
        d['ttc']=row['ttc']
        d['release_s']=row['release']
        d['landmarks']=row['seen']
        d['observed_D']=row['seen'].get('D')
        d['cues']=None
        out[row['restart']].append(d)
    return out


def cohort(arm,games):
    for seed,g in enumerate(games,1):
        if arm=='PC7':
            measures=read(ROOT/f'measure-{seed}.json.gz')
            probe=decisions(read(ROOT/f'probe-{seed}.json.gz'))
        else:
            measures=g['observations']
        g['measurement']=measures
        for c in g['play_calls']:
            n=c['requested'][0][1]
            if n not in CARDS:
                continue
            key=c['restart_id']
            card=c.get('attack_card',{})
            ds=probe[key] if arm=='PC7' else card.get('decisions',[])
            passes=[a for a in measures['passes'] if c['t_ms']<=a['t']<c['result']['end_ms'] and
                    a['pid'] in c.get('labels',{}).get('attack',{}).values()]
            branch=card.get('branch') or 'none'
            if ds and ds[-1]['choice']=='play:CARD:scan':
                branch='scan'
            yield dict(seed=seed,call=c,name=n,executed=c['offence'][1]==n,decisions=ds,
                       branch=branch,passes=passes,route=measures['routes'].get(str(key)))


def coverage(sub):
    ds=[d for p in sub for d in p['decisions']]
    cues=[c for d in ds for c in (d['cues'] or [])]
    gates=[g for d in ds for g in d['gates']]
    releases=[a for p in sub for a in p['passes']]
    scans=sum(d['choice']=='play:CARD:scan' for d in ds)
    return (len(sub),sum(p['executed'] for p in sub),len(ds),
            sum(c['true'] is not None for c in cues) if cues else '—',
            sum(c['true'] is True for c in cues) if cues else '—',
            sum(not g['failed'] for g in gates) if cues else '—',
            len(ds)-scans,scans,len(releases),sum(a['complete'] for a in releases))


def report_cards(arm,calls):
    print('##',arm,'card calls and handler decisions\n')
    print('Calls group by request. Actions exclude scans. Release and catch columns count offensive open-play passes through the next restart, including subsequent live play. Feasible counts include exits, before menu competition. PC7 lacks negatives and full clearance logs.\n')
    rows=[]
    funnel=[]
    timing=[]
    strat=[]
    for n in [*CARDS,'All']:
        sub=[r for r in calls if r['name']==n or n=='All']
        ds=[d for r in sub for d in r['decisions']]
        branches=Counter(r['branch'] for r in sub)
        rows.append((n,*coverage(sub),*(rate(branches[k],len(sub)) for k in ('first','counter','exit')),branches['none']))
        first=Counter()
        allfails=Counter()
        for d in ds:
            for g in d['gates']:
                a=g['action']
                if g['branch']!='first' or not isinstance(a,str) or a=='give':
                    continue
                failed=g['failed']
                chosen=d['choice']=='play:CARD:'+a
                first['chosen' if chosen else next(iter(failed),'other')]+=1
                allfails.update(failed)
        funnel.append((n,first.total(),first['chosen'],counts(k for k in first.elements() if k!='chosen'),counts(allfails.elements())))
        timing.append((n,q(d['ttc'] for d in ds),q(d['release_s'] for d in ds),sum(d['pressure'] for d in ds),
                       sum(d['late'] for d in ds),q(d['race'] for d in ds if 'race' in d),
                       q(min(r) for d in ds for r in d.get('races',{}).values())))
        for mirror in 'NM':
            for scheme in ('FREE','MAN'):
                for kind in ('scrim','snap40'):
                    part=[r for r in sub if r['call']['mirror']==mirror and r['call']['kind']==kind and
                          r['call']['defence'][:2]==['10-1-0 Set',scheme]]
                    strat.append((n,mirror,scheme,kind,*coverage(part)))
    cols='Requests/Executed/Decisions/Observed/True/Feasible/Actions/Scans/Released/Caught'
    table('Card/'+cols+'/First/Counter/Exit/No branch',rows)
    print('### First pass predicates\n\nOne count per true predicate. A target label can also be an exit. First failure follows the recorded gate order. Other includes earlier choices, contact, scoring and unlogged PC7 safety gates. Co-failures overlap.\n')
    table('Card/True/Selected/First failure/All observed failures',funnel)
    print('### Times in seconds, finite P10 · P50 · P90\n')
    table('Card/TTC/Release/Pressured/Late/Channel margin/Path minimum per defender',timing)
    print('### SET strata, including empty cells\n')
    table('Card/Mirror/SET/Start/'+cols,strat)
    print('### Dagger and Seam paths\n\nTime from snap until D first crosses +11 m and cuts inward for Dagger, or crosses midfield for Seam. Blocks count engagements involving D. Seen samples use handler belief. Depth in metres. Dash means unavailable or not reached before termination.\n')
    paths=[]
    for r in calls:
        if r['name'] not in ('Dagger','Seam'):
            continue
        o=r['route']
        path=o['path'] if o else []
        seen=[d['observed_D'] for d in r['decisions'] if d['observed_D']]
        cut=next((t-o['snap'] for t,x,y,w in path if (x>=11 and w<0 if r['name']=='Dagger' else y<=0)),'—')
        paths.append((r['seed'],r['call']['restart_id'],r['name'],cut,
                      round(max(x for t,x,y,w in path),2) if path else '—',len(o['blocks']) if o else '—',
                      rate(len(seen),len(r['decisions'])),q(a[0] for a in seen),
                      path[-1][0]-o['snap'] if path else '—',r['call'].get('attack_card',{}).get('end')))
    table('Seed/Restart/Card/Break ms/Maximum depth/Blocks/D seen/Seen depth/Last sample ms/End',paths)


def ranges(data):
    print('## Pass lengths\n\nDistance at pass release to the named receiver in metres. Completion is next direct control by a different teammate. Excludes restart deliveries and handoffs.\n')
    bands=defaultdict(lambda:defaultdict(list))
    for arm,games in data.items():
        for g in games:
            for event in g['measurement']['passes']:
                k=int(event['length']//5) if event['length'] is not None else -1
                bands[k][arm].append(event['complete'])
    table('Distance/PC7 completed/PC8 completed',[(f'{5*k}–{5*k+5}' if k>=0 else 'No target',
            *(rate(sum(row[a]),len(row[a])) for a in data)) for k,row in sorted(bands.items())])
    print('### PC8 observed range by sample rating decile\n\nPlayers ranked once across both teams, ties ordered by source ID. Maximum believed distance among ordinary non-handoff pass values surviving range, lane and exit checks. This is not the physical ceiling.\n')
    spans=defaultdict(list)
    quick=Counter()
    for g in data['PC8']:
        for who,z in g['measurement']['ranges'].items():
            spans[who].append(z)
        quick.update(g['measurement']['quick'])
    rows=[]
    for stat in ('power','accuracy'):
        ids=sorted(spans,key=lambda k:(spans[k][0][stat],k))
        for i in range(10):
            group=ids[i*len(ids)//10:(i+1)*len(ids)//10]
            a=[spans[k][0][stat] for k in group]
            ds=[max(v['maximum'] for v in spans[k]) for k in group]
            if group:
                rows.append((stat,i+1,len(a),f'{min(a):.3f}–{max(a):.3f}',q(ds),round(max(ds),2)))
    table('Rating/Decile/Players/Range/Player maxima P10 P50 P90/Max',rows)
    print('Quick candidates over 22 m among physically reachable distance checks',rate(quick['over22'],quick['checks']))


def main():
    print('# RB-3.50d sample evidence\n')
    pc={'PC7':games(OLD/'one',4),'PC8':games(ROOT/'one',4)}
    eb=games(ROOT/'eb',2)
    refs=json.loads((ROOT.parent/'soak/identities-k10.json').read_text())
    summaries=[]
    for arm,group in {**pc,'EB7':eb}.items():
        for g in group:
            assert g['status']=='final' and g['invariants']=='passed'
            if arm!='PC7':
                lane=read(ROOT/('four' if arm=='PC8' else 'eb4')/f"games/ga-s0{g['seed']}.json.gz")
                assert all(lane[k]==v for k,v in g.items() if k!='observations')
            if g['seed']==1:
                assert all(g[k]==v for k,v in refs[g['config']].items())
            summaries.append((arm,g['seed'],str(g['score']),g['steps'],len(g['play_calls']),counts(
                v for c in g['play_calls'] for v in c['fallbacks'].values()),g['trace_hash']))
    table('Arm/Seed/Score/Steps/Calls/Fallbacks/Trace',summaries)
    for arm,group in pc.items():
        p=[sum(g['score'].values())/len(g['box_score']['possessions']) for g in group]
        print(arm,'points per ledger possession by game',', '.join(f'{x:.3f}' for x in p),'mean ± SE',se(p)+'\n')
    from .staging import report
    report()
    for arm,group in pc.items():
        report_cards(arm,list(cohort(arm,group)))
    from .comparison import compare
    compare(pc)
    ranges(pc)


if __name__=='__main__':
    main()
