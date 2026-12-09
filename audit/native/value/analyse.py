import json,sys,collections,statistics as st
G=[json.load(open(f)) for f in sys.argv[1:]]
M=[m for g in G for m in g['moments'] if m.get('pts') is not None]
P=[p for g in G for p in g['passes'] if p.get('pts') is not None]
# empirical value of possession by distance to goal (10 m bands) and tackle count
V=collections.defaultdict(list)
for m in M: V[(min(9,int(m['dgoal']//10)),min(2,m['tc']))].append(m['pts'])
def val(dgoal,tc):
    k=(min(9,int(dgoal//10)),min(2,tc)); v=V.get(k)
    return st.mean(v) if v and len(v)>=8 else None
print('games',len(G),'moments',len(M),'passes+handoffs',len(P))
print('VALUE OF POSSESSION (expected points to end of possession) by distance to goal, tackle count 0/1/2')
for b in range(10):
    print(f'  {b*10:3d}-{b*10+10:3d} m', '  '.join(f"{st.mean(V[(b,t)]):5.2f} (n{len(V[(b,t)]):4d})" if len(V.get((b,t),[]))>=8 else '   -          ' for t in range(3)))
for kind in ('pass','handoff'):
    S=[p for p in P if p['kind']==kind]; n=len(S)
    if not n: continue
    q=lambda xs,f: sorted(xs)[int(f*(len(xs)-1))]
    holds=[p['hold'] for p in S if p['hold'] is not None]
    gains=[p['gain'] for p in S if p['gain'] is not None]
    print(f'\n{kind.upper()}  n={n}  per team-game {n/len(G)/2:.0f}')
    print('  hold before release s: p25 %.2f median %.2f p75 %.2f; within 1 s %.0f%%'%(q(holds,.25),q(holds,.5),q(holds,.75),100*sum(h<1 for h in holds)/len(holds)))
    print('  carrier open run ahead: median %.1f m; >=10 m open %.0f%%; >=15 m %.0f%%'%(q([p['run'] for p in S],.5),100*sum(p['run']>=10 for p in S)/n,100*sum(p['run']>=15 for p in S)/n))
    print('  nearest defender: median %.1f m; none within 5 m %.0f%%'%(q([p['near'] for p in S],.5),100*sum(p['near']>5 for p in S)/n))
    print('  gain to receiver: median %.1f m; sideways or back (<2 m) %.0f%%'%(q(gains,.5),100*sum(g<2 for g in gains)/len(gains)))
    print('  open run >=10 m AND passed sideways/back: %.0f%%'%(100*sum(p['run']>=10 and p['gain'] is not None and p['gain']<2 for p in S)/n))
    print('  teammates reachable through an open lane: median %d; ahead of the ball median %d; zero ahead %.0f%%'%(q([p['reach'] for p in S],.5),q([p['reach_ahead'] for p in S],.5),100*sum(p['reach_ahead']==0 for p in S)/n))
    # value change: receiver spot value minus release spot value (same tackle count), where both cells exist
    dv=[]
    for p in S:
        if p['gain'] is None: continue
        a=val(p['dgoal'],p['tc']); b=val(p['dgoal']-p['gain'],p['tc'])
        if a is not None and b is not None: dv.append(b-a)
    if dv: print('  spot-value change (receiver spot minus release spot): mean %+.3f, median %+.3f, >0 %.0f%%, n=%d'%(st.mean(dv),q(dv,.5),100*sum(x>0.005 for x in dv)/len(dv),len(dv)))
