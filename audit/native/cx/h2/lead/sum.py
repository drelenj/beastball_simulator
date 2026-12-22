import csv,collections,sys,os
for a in sys.argv[1:]:
    v,l=a.split(':'); d=f'/home/claude/v/{v}/{l}/'
    P=list(csv.DictReader(open(d+'plays.csv')));D=list(csv.DictReader(open(d+'drill.csv')))
    E=collections.Counter(r['end'] for r in P);C=collections.Counter(r['cause'] for r in D)
    ms=sum(int(r['ms']) for r in P)/len(P)/1000
    com=sum(int(r['committed']) for r in D);t=sum(int(r['tackle']) and int(r['committed']) for r in D)
    s=f"{v:9} {l} n{len(P)} ends {dict(E)} mean {ms:.1f}s | committed {com} tackles {t} causes {dict(C)}"
    if l=='PL1':
        T=list(csv.DictReader(open(d+'thrown.csv')));A=[r for r in csv.DictReader(open(d+'live_arms.csv')) if r['arm']=='a']
        s+=f" | thrown {len(T)} arcs {dict(collections.Counter(r['arc'] for r in T))} completed {E.get('target',0)} reachable {sum(int(r['reachable']) for r in A)}/{len(A)} believed {sum(float(r['belief']) for r in T)/max(1,len(T)):.2f}"
    print(s)
