"""BLITZ-1 evaluation (Claude): D4 parity table and KEEP-rule decisions for C1-C5 vs E1 on DEV."""
import gzip,json,glob,statistics as st,sys,os
R=sys.argv[1]
G={}
for f in glob.glob(R+'/*.json.gz'):
    d=json.loads(gzip.decompress(open(f,'rb').read())); a,g=os.path.basename(f)[:-8].split('-',1); G[(a,g)]=d
def tt(d,k): return [t.get(k,0) for t in d['box']['teams']]
def end(d,reasons):
    n=sum(1 for p in d['box']['possessions'] if p['end_reason'] in reasons); return n/2
def m(d):
    s='A' if d['stronger']=='A' else 'B'; o='B' if s=='A' else 'A'; return d['score'][s]-d['score'][o]
def metrics(d):
    tb=d['box']['teams']
    poss=sum(tt(d,'possessions'))/2
    return dict(possessions=poss,
        interceptions=sum(tt(d,'interceptions_thrown'))/2,
        boundary=end(d,('boundary',)),
        clock=end(d,('possession_expiry',)),
        attempts=100*sum(tt(d,'possessions_ending_in_attempt'))/sum(tt(d,'possessions')),
        points=sum(tt(d,'points'))/2, margin=m(d))
print('## D4 stronger-team margin (wide DEV pairs)')
arms=['E1','G1','G2','G3','G4','G5','GA']
print('| game | strength gap | '+' | '.join(arms)+' |'); print('|'+'---|'*(len(arms)+2))
deltas={a:[] for a in arms}
for i in (1,2,3,4):
    gid=f'dev-wide-{i}'; base=G.get(('E1',gid))
    row=[]
    for a in arms:
        d=G.get((a,gid))
        if d is None: row.append('—'); continue
        row.append(f"{m(d):+d}" + ('' if a=='E1' else f" ({m(d)-m(base):+d})"))
        if a!='E1': deltas[a].append(m(d)-m(base))
    s=base['strength']; print(f"| {gid} | {abs(s[0]-s[1]):.1f} | "+' | '.join(row)+' |')
print('| mean change | | | '+' | '.join(f"{st.mean(deltas[a]):+.1f} ± {st.stdev(deltas[a])/2:.1f}" for a in arms[1:])+' |')
print()
print('## Candidates vs E1 on 12 DEV games (paired change per team per game, ± paired SE)')
dev=[f'dev-{b}-{i}' for b in ('tight','medium','wide') for i in (1,2,3,4)]
keys=['possessions','interceptions','boundary','clock','attempts','margin_mw','points']
print('| cand | n | '+' | '.join(keys)+' |'); print('|'+'---|'*(len(keys)+2))
for c in ('C1','C2','C3','C4','C5'):
    diffs={k:[] for k in keys}
    for g in dev:
        a,b=G.get((c,g)),G.get(('E1',g))
        if not a or not b: continue
        ma,mb=metrics(a),metrics(b)
        for k in keys:
            if k=='margin_mw':
                if 'tight' not in g: diffs[k].append(ma['margin']-mb['margin'])
            else: diffs[k].append(ma[k]-mb[k])
    n=len(diffs['possessions'])
    cells=[]
    for k in keys:
        x=diffs[k]; mu=st.mean(x); se=st.stdev(x)/len(x)**.5
        flag=' *' if abs(mu)>2*se else ''
        cells.append(f"{mu:+.2f} ± {se:.2f}{flag}")
    print(f'| {c} | {n} | '+' | '.join(cells)+' |')
print('\n(* = beyond 2 paired SE)')
