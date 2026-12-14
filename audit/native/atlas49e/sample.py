"""Offline verification, seed-1 pins and checkpoint tables for 49e."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean, stdev
import gzip
import json
from math import sqrt
from audit.native.soak.run import CONFIGS, DEFAULT_TEAMS
from native.rulebook.playbook import legal_calls, MANUAL
from native.rulebook.adaptive import load

ROOT=Path(__file__).parent
PINS=ROOT.parent/'soak/identities-k10.json'
FIELDS=('score','trace_hash','state_hash','config_digest','workbook_sha256')
PC='FINAL4_K10_PC4'
EB='FINAL4_K10_ATLAS_EB3'


def read(arm,seed,folder):
    path=ROOT/folder/'games'/f'ga-s{seed:02d}.json.gz'
    row=json.loads(gzip.decompress(path.read_bytes()))
    assert row['status']=='final' and row['invariants']=='passed'
    assert row['seed']==seed and row['config']==arm and tuple(row['teams'])==tuple(DEFAULT_TEAMS)
    return row


def pin():
    data=json.loads(PINS.read_text())
    for arm,folder in ((PC,'one'),(EB,'eb')):
        row=read(arm,1,folder)
        data[arm]={k:row[k] for k in FIELDS}
    PINS.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')


def avg(xs):
    xs=list(xs)
    if not xs:
        return '—'
    return f'{mean(xs):.3f} ± {stdev(xs)/sqrt(len(xs)):.3f}' if len(xs)>1 else f'{xs[0]:.3f}'


def table(headers,rows):
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers),*rows])


def verify(arm,seed,folder,other):
    row=read(arm,seed,folder)
    f=f'games/ga-s{seed:02d}.json.gz'
    assert (ROOT/folder/f).read_bytes()==(ROOT/other/f).read_bytes()
    if seed==1:
        assert {k:row[k] for k in FIELDS}==json.loads(PINS.read_text())[arm]
    return row


def calls(row):
    counts=Counter()
    for r in row['play_calls']:
        off,d=tuple(r['offence']),tuple(r['defence'])
        a,b=legal_calls(r['kind'],r['distance'],CONFIGS[row['config']])
        assert off in a and d in b
        assert off[0]==r['formation'] and d[0]==r['alignment']
        if row['config']==EB:
            for t,c in r['coaching'].items():
                role='offence' if t==r['team'] else 'defence'
                assert c['n0']==weights[role]
        for key,item in zip(('formation','play','alignment','scheme'),(*off[:2],*d[:2])):
            counts[key,item]+=1
        for reason in set(r['fallbacks'].values()):
            counts['fallback',reason]+=1
        for event in r.get('switch_calls',[]):
            counts['take',event['event']]+=1
        if row['config']==PC:
            for name in (off[1],d[1]):
                if name in MANUAL:
                    plays[MANUAL[name]].append(r)
    return counts


def zones():
    groups=defaultdict(list)
    for seed in range(1,5):
        data=json.loads((ROOT/f'zone-{seed}.json').read_text())
        for z in data['rows'].values():
            if 'snap' in z:
                groups[z['scheme']].append(z)
    for name,rows in sorted(groups.items()):
        breaks=[z['breakthrough'] for z in rows if 'breakthrough' in z]
        catches=[z for z in rows if z['catches']]
        yac=[z['after_m']/.9144 for z in rows if 'after_m' in z]
        active=[z for z in rows if z['defender_ms']]
        assert breaks and active
        def unclaimed(z):
            return any(not c['marked'] for c in z['catches'])
        yield [name,len(rows),len(breaks),sum(z.get('reception',0) for z in rows),
               avg(t/1000 for t,x,i in breaks),avg(x for t,x,i in breaks),
               f'{sum(map(unclaimed,rows))}/{len(rows)} ({mean(map(unclaimed,rows)):.1%})',
               f'{sum(map(unclaimed,catches))}/{len(catches)}',len(yac),avg(yac),len(active),
               avg(z['hold_ms']/1000/(9 if name=='BASE_ZONE' else 11) for z in active),
               f"{sum(z['hold_ms'] for z in active)/sum(z['defender_ms'] for z in active):.1%}"]


if __name__=='__main__':
    weights=load(v3=True)[2]
    plays=defaultdict(list)
    pin()
    all_counts=[]
    games=[]
    for arm,n,folder,other in [(PC,4,'one','four'),(EB,2,'eb','eb4')]:
        rows=[verify(arm,i,folder,other) for i in range(1,n+1)]
        counts=list(map(calls,rows))
        all_counts.append(counts)
        for r,h in zip(rows,counts):
            games.append([arm,r['seed'],'–'.join(str(r['score'][t]) for t in 'AB'),len(r['play_calls']),
                          ', '.join(f'{k} × {v}' for (g,k),v in h.items() if g=='fallback') or '0',
                          ' / '.join(str(h['take',k]) for k in ('sent','received','executed'))])
    pc,eb=all_counts
    items=sorted(set().union(*pc,*eb))
    shares=[]
    for g,k in items:
        num=sum(h[g,k] for h in eb)
        denom=sum(v for h in eb for (label,_),v in h.items() if label==g)
        shares.append([g,k,sum(h[g,k] for h in pc),avg(h[g,k]/2 for h in pc),num,
                       f'{num/denom:.2%}' if denom else '—'])
    outcomes=[]
    for card in sorted(set(MANUAL.values())):
        xs=plays[card]
        pts=[r['result']['points'][r['team']]-r['result']['points']['B' if r['team']=='A' else 'A'] for r in xs]
        reasons=Counter(r['result']['reason'] for r in xs)
        outcomes.append([card,len(xs),avg(pts),', '.join(f'{k} × {n}' for k,n in sorted(reasons.items())) or '—'])
    report=[table(['Arm','Seed','A–B','Snaps','Fallback snaps','Sent / delivered / executed'],games),
            table(['Group','Selection','PC4 count','PC4 per team-game ± SE','EB3 count','EB3 share'],shares),
            table(['Card','n','Offence net points per play ± SE','Ends'],outcomes),
            table(['Scheme','n','Past row','Of which catches','Seconds','Metres','Unclaimed / plays','Unclaimed / catch plays','Contacts','Yards after contact','Crossed line','Anchor seconds','Time share'],list(zones()))]
    (ROOT/'tables.md').write_text('\n\n'.join(report)+'\n')
