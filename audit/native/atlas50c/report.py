"""Generate sample tables and check the raw one/four lane files."""
from collections import Counter
from statistics import mean, stdev
from math import sqrt
from .diagnose import ROOT, table, CARDS, game
from audit.native.soak.run import BOOK, preflight_reference


def report():
    results={}
    for cfg,one,four,n in [('FINAL4_K10_PC7','one','four',4),('FINAL4_K10_ATLAS_EB6','eb','eb4',2)]:
        games=[]
        for seed in range(1,n+1):
            path=f'games/ga-s0{seed}.json.gz'
            assert (ROOT/one/path).read_bytes()==(ROOT/four/path).read_bytes()
            g=game(one,seed)
            assert g['status']=='final' and g['invariants']=='passed'
            assert g['config']==cfg and g['seed']==seed
            if seed==1:
                assert all(g[k]==v for k,v in preflight_reference(cfg,BOOK).items())
            games.append(g)
        results[one]=games
    print('# Garvian Guardians vs Ala Apex\n')
    table('Config/Seed/Score/Steps/Plays/Fallbacks/Trace',
          [(g['config'],g['seed'],f"{g['score']['A']}–{g['score']['B']}",g['steps'],len(g['play_calls']),
            sum(len(c['fallbacks']) for c in g['play_calls']),g['trace_hash']) for games in results.values() for g in games])
    print('## First-read share by card\n')
    print('Numerator is the last logged branch first. Denominator includes calls with no decision. The parenthesized number is the subset ending on scan. '
          'These are unpaired snap counts within paired games. The random samples need not contain the same cards. A dash means the card was never called.\n')
    def counts(games,page=None):
        calls=[p['attack_card'] for g in games for p in g['play_calls'] if 'attack_card' in p
               and (page is None or p['attack_card']['page']==page)]
        n=len(calls)
        if not n:
            return '—'
        f=sum(c['branch']=='first' for c in calls)
        scans=sum(bool(c['decisions']) and c['decisions'][-1]['choice']=='play:CARD:scan' for c in calls)
        return f'{f}/{n} · {100*f/n:.1f}% ({scans})'
    before=[game('../atlas50b/one',s) for s in range(1,5)]
    arms=before,results['one']
    table('Page/Call/PC6/PC7',[(c.page,c.form+' '+n,*(counts(g,c.page) for g in arms)) for n,c in CARDS.items()]
          +[('All','Pooled',*(counts(g) for g in arms))])
    def share(g):
        calls=[p['attack_card'] for p in g['play_calls'] if 'attack_card' in p]
        return 100*sum(c['branch']=='first' for c in calls)/len(calls)
    diffs=[share(b)-share(a) for a,b in zip(*arms,strict=True)]
    print(f'Equal-weight game differences in percentage points, PC7 minus PC6, mean ± paired SE {mean(diffs):.2f} ± {stdev(diffs)/sqrt(len(diffs)):.2f}.\n')
    print('## EB6 executed calls\n')
    calls=[g['play_calls'] for g in results['eb']]
    print('Shares pool both games. The last column weights the games equally. Unlisted calls have zero observations.\n')
    rows=[]
    for key in ('formation','play','posture','scheme','resolved_front'):
        counters=[Counter(p['offence'][1] if key=='play' else p['defence'][1] if key=='scheme' else p[key]
                          for p in c) for c in calls]
        for label,total in sorted(sum(counters,Counter()).items()):
            shares=[100*x[label]/len(c) for x,c in zip(counters,calls)]
            rows.append((key,label,total,f'{total/sum(map(len,calls)):.2%}',f'{mean(shares):.2f} ± {stdev(shares)/sqrt(2):.2f}'))
    table('Field/Executed/N/Pooled/Mean game % ± SE',rows)
    print('## EB6 requested calls before fallback\n')
    rows=[]
    for key,team,slot in [('formation',0,0),('play',0,1),('posture',1,0),('scheme',1,1)]:
        c=Counter(p['requested'][team][slot] for g in calls for p in g)
        rows.extend((key,k,n,f'{n/c.total():.2%}') for k,n in sorted(c.items()))
    table('Field/Requested/N/Pooled',rows)
    print('Fallbacks by restart',dict(Counter((g['config'],g['seed'],str(p['fallbacks'])) for games in results.values()
                        for g in games for p in g['play_calls'] if p['fallbacks'])) or 'none')


if __name__=='__main__':
    report()
