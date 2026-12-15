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


def rows(folder, replay, n):
    assert len(games(folder)) == len(games(replay)) == n
    results=[]
    for i,p in enumerate(games(folder),1):
        assert p.name == f'ga-s{i:02d}.json.gz'
        assert p.read_bytes() == (ROOT/replay/'games'/p.name).read_bytes(), p
        r=load(p)
        assert r['seed']==i
        results.append(r)
    return results


def detail(results):
    from native.rulebook.attacks import CARDS
    totals=Counter()
    cards=[]
    for n,c in CARDS.items():
        by_game=[[p['attack_card'] for p in g['play_calls'] if p.get('attack_card',{}).get('page')==c.page]
                 for g in results]
        runs=sum(by_game,[])
        assert all(r['end'] for r in runs)
        count=Counter(d['branch'] for r in runs for d in r['decisions'])
        count.update(dict(skips=sum(len(r['frozen_skips']) for r in runs),
                          calls=len(runs),unread=sum(not r['decisions'] for r in runs)))
        totals.update(count)
        cards.append((c.page,c.form+' '+n,count['calls'],estimate([len(x)/2 for x in by_game]),
                      *[count[k] for k in ('first','counter','exit','skips','unread')]))
    print('\n### PC6 called cards\n')
    print('Both mirrors pooled. The three branch columns count all handler decisions including repeat reads. '
          'Skips count distinct frozen jobs per call. Unread means no handler decision was logged.\n')
    table(['Page','Card','Calls','Per team-game ± SE','First','Counter','Exit','Skips','Unread'],cards)
    print('\nTotals by counter',dict(sorted(totals.items())))
    ends=Counter(p['attack_card']['end'] for g in results for p in g['play_calls'] if 'attack_card' in p)
    last=Counter(p['attack_card']['branch'] or 'unread' for g in results for p in g['play_calls'] if 'attack_card' in p)
    print('\nLast logged branch per card call',dict(sorted(last.items())))
    print('\nScript endings',dict(sorted(ends.items())))


def main():
    for label,gameset in [('PC6',rows('one','four',4)),('EB5',rows('eb','eb4',2))]:
        print(f'\n### {label} games\n')
        calls=[g['play_calls'] for g in gameset]
        table(['Seed','Garvian','Ala','Calls','Cards','Fallbacks','Steps'],
              [(g['seed'],g['score']['A'],g['score']['B'],len(c),sum('attack_card' in p for p in c),
                sum(len(p['fallbacks']) for p in c),g['steps']) for g,c in zip(gameset,calls)])
        fallback=Counter((side,reason) for c in calls for p in c for side,reason in p['fallbacks'].items())
        print('\nFallbacks by side and reason',dict(sorted(fallback.items())) or 'none')
        if label=='PC6':
            detail(gameset)
        else:
            print('\n### EB5 call shares\n')
            print('Only observed labels appear. Other legal choices had zero executions. Both shares use the executed call after any fallback.\n')
            sums=[]
            for group in ('formation','play','posture','scheme','resolved_front'):
                counters=[Counter((p['offence'][1] if group=='play' else p['defence'][1] if group=='scheme'
                                   else p[group]) for p in c) for c in calls]
                for k,total in sorted(sum(counters,Counter()).items()):
                    sums.append((group,k,total,f'{total/sum(map(len,calls)):.2%}',
                                 estimate([100*d[k]/len(c) for c,d in zip(calls,counters)])))
            table(['Field','Call','Count','Pooled','Mean game % ± SE'],sums)
    print('\nSE uses the sample SD across games divided by the square root of the game count.')


if __name__=='__main__':
    main()
