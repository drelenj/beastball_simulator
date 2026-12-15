"""Offline only. No truth join is used."""
import json,gzip,sys
from collections import Counter, defaultdict
from pathlib import Path
from native.designer import cue_sheet
from native.rulebook.attacks import CARDS
from native.attack_options import progression
from native.attack_reads import revised

ROOT=Path(__file__).parent
OLD=ROOT.parent/'atlas50c'


def read(p):
    return json.load(gzip.open(p))


def old(r):
    m={int(i):v for i,v in r['marks'].items()}
    args=(r['name'],r['role'],r['seen'],m,r['scan_age'],r['step'],r['kept'],r['can_run'])
    a=revised(*args)
    return a if a is not None else progression(*args)


def run(data):
    prev={}
    for r in data:
        n=r['name']
        key=r['seed'],r['restart'],r['role']
        facts=prev.setdefault(key,{})
        s=dict(r['seen'])
        if n=='Boot' and not r['kept']:
            facts['rollout']=None
        for k in 'DFJ':
            if k in s and s[k][2]>0:
                facts['released_'+k]=True
        marks={int(i):v for i,v in r['marks'].items()}
        if n=='Mirror' and 'H' in s and 10 in marks and abs(marks[10][1])-abs(s['H'][1])>=.5:
            facts.setdefault('due',r['age']+r['step'])
        facts['switch_due']=r['age']>=facts.get('due',float('inf'))
        a=old(r)
        b=cue_sheet(n,r['role'],s,marks,r['age'],r['step'],r['kept'],facts)
        yield dict(name=n,role=r['role'],seed=r['seed'],now=r['now'],pc7=a,designer=b)


def table(data):
    print('|Card|Decisions|PC7 true|Designer true|Off→on|On→off|Unknown|Missing inputs (first missing per condition)|')
    print('|---|---:|---:|---:|---:|---:|---:|---|')
    for name in CARDS:
        subset=[r for r in data if r['name']==name]
        counts=Counter()
        missing=Counter()
        for r in subset:
            a=any(b=='first' for b,t in r['pc7'])
            bs=[o['true'] for o in r['designer'] if o['branch']=='first']
            b=True if any(bs) else None if None in bs else False
            counts[a,b]+=1
            missing.update(o['unknown'] for o in r['designer'] if o['unknown'])
        print('|',name,'|',len(subset),'|',sum(v for (x,y),v in counts.items() if x),'|',
              sum(v for (x,y),v in counts.items() if y),'|',counts[False,True],'|',counts[True,False],'|',
              counts[True,None]+counts[False,None],'|',', '.join(f'{k} ×{v}' for k,v in missing.items()),'|')


if __name__=='__main__':
    fresh='--recovered' in sys.argv
    rows=sum(([dict(r,seed=s) for r in read(ROOT/f'probe-{s}.json.gz')] for s in range(1,5)),[]) if fresh else read(OLD/'decisions.json.gz')
    data=list(run(rows))
    print('# PC7 recovered beliefs' if fresh else '# Pre-simulation replay of archived PC6 beliefs')
    print('\nAny true first predicate before feasibility, including default keep cues. Missing comparisons cannot switch a case to false. Counts are conditional on the original path. Replay cannot predict movement following another choice.\n')
    table(data)
    print('\nNumbers in missing inputs are mark numbers. Letters denote teammate tracks. Catch projection, contest, travel races, seal and lead geometry, legal mesh, individual TTC, rollout velocity and release cues unavailable in the archive remain unknown. Observed positive depth velocity is evidence of release. Rows include unknown counter cues even if another first cue was true.')
    if not fresh:
        c=Counter(p['offence'][1] for i in range(1,5) for p in read(OLD/f'one/games/ga-s0{i}.json.gz')['play_calls']
                  if 'attack_card' in p for _ in p['attack_card']['decisions'])
        print('\nPC7 archive lacks the observations for all decisions. Counts by card follow.\n')
        for name in CARDS:
            print('-',name,c[name])
    (ROOT/('recovered.json.gz' if fresh else 'offline.json.gz')).write_bytes(gzip.compress(json.dumps(data).encode(),mtime=0))
