"""Reproduce the sample tables and check compressed replay equality."""
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import mean,stdev

ROOT = Path(__file__).parent


def estimate(xs):
    return f'{mean(xs):.3f} ± {stdev(xs)/len(xs)**.5:.3f}' if len(xs)>1 else str(xs)


def games(folder):
    return sorted((ROOT/folder/'games').glob('*.json.gz'))


def load(p):
    g=json.loads(gzip.decompress(p.read_bytes()))
    assert g['status']=='final' and g['invariants']=='passed'
    return g


def table(labels,rows):
    print('| '+' | '.join(labels)+' |')
    print('|'+' --- |'*len(labels))
    for row in rows:
        print('| '+' | '.join(str(s) for s in row)+' |')
    print()


def zones():
    for folder in ('before','one'):
        data=[z for n in range(1,5) for z in json.loads((ROOT/folder/f'zone-{n}.json').read_text()).values()
              if 'snap' in z]
        for scheme in ('Grid','ZONE_DROP'):
            rows=[z for z in data if (z['scheme']=='ZONE_DROP')==(scheme=='ZONE_DROP')]
            times=[r['breakthrough'] for r in rows if 'breakthrough' in r]
            catches=[e for r in rows for e in r['catches']]
            unclaimed=sum(not e['marked'] for e in catches)
            held=sum(r['hold_ms'] for r in rows)
            total=sum(r['defender_ms'] for r in rows)
            yield ('off' if folder=='before' else 'on',scheme,len(rows),f'{held/total:.1%}',len(times),
                   estimate([t[0]/1000 for t in times]),estimate([t[1] for t in times]),
                   f'{unclaimed}/{len(catches)}')


def main():
    assert len(games('one'))==len(games('before'))==len(games('four'))==4
    for p in games('one'):
        assert p.read_bytes()==(ROOT/'four/games'/p.name).read_bytes()
    results=[load(p) for p in games('one')]
    for p in games('before'):
        load(p)
    print('### PC5 games\n')
    table(['Seed','Garvian','Ala','Calls','Staged','Stationary','Cancelled','Fallbacks'],
          [(n,*[r['score'][t] for t in 'AB'],len(r['play_calls']),
            *[sum(c['staging']==stage for c in r['play_calls']) for stage in ('staged','stationary','cancelled')],
            sum(bool(c['fallbacks']) for c in r['play_calls'])) for n,r in enumerate(results,1)])
    counts=[]
    for r in results:
        count=Counter()
        for c in r['play_calls']:
            for field in ('formation','display_formation','resolved_front','posture','staging'):
                count[field,c[field]]+=1
            count['play',c['offence'][1]]+=1
            for k,v in c['fallbacks'].items():
                count['fallbacks',k+' '+v]+=1
        counts.append(count)
    print('### Calls per team-game\n')
    table(['Dimension','Entry','Total','Mean ± SE'],
          [(*key,sum(c[key] for c in counts),estimate([c[key]/2 for c in counts]))
           for key in sorted(set().union(*counts))])
    print('### Zone pursuit\n')
    table(['Pursuit','Scheme','Snaps','Anchor share','Breaks','Seconds','Metres','Unclaimed / catches'],zones())


if __name__=='__main__':
    main()
