"""Head-to-head from an alternating-side soak: side X is team A on odd seeds, team B on even seeds.
usage: python3 headtohead.py GAMES_DIR LABEL_X LABEL_Y"""
import json,gzip,glob,collections,statistics as st,sys
d,lx,ly=sys.argv[1:4]
G=[json.load(gzip.open(f)) for f in glob.glob(d+'/*.json.gz')]
pairs=collections.defaultdict(list); wins=0; px=[];py=[]
for g in G:
    x='A' if g['seed']%2 else 'B'; y='B' if x=='A' else 'A'
    m=g['score'][x]-g['score'][y]; wins+=m>0; px.append(g['score'][x]); py.append(g['score'][y])
    pairs[tuple(sorted(g['teams']))].append(m)
pm=[st.mean(v) for v in pairs.values() if len(v)==2]; se=st.stdev(pm)/len(pm)**.5
print(f'games {len(G)}, pairings both ways {len(pm)}')
print(f'{lx} margin vs {ly}: {st.mean(pm):+.2f} per game (paired SE {se:.2f}, z {st.mean(pm)/se:+.2f}); {lx} wins {wins} of {len(G)} ({100*wins/len(G):.1f}%)')
print(f'points: {lx} {st.mean(px):.1f}, {ly} {st.mean(py):.1f}')
