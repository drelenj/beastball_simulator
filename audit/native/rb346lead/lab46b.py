import pickle,collections,math,statistics as st
rows=pickle.load(open('/tmp/lab46/rows.pkl','rb'))
SP=['S40','R-own40','R-50','R-opp40','R-opp30','R-opp20','R-opp10']
spots=sorted({r['spot'] for r in rows}); print('spots',spots)
cell=collections.defaultdict(list)
for r in rows: cell[(r['arm'],r['spot'],r['off'],r['dfn'])].append(r)
def seedmeans(rs,key):
    by=collections.defaultdict(list)
    for r in rs: by[r['seed']].append(r[key])
    return {s:sum(v)/len(v) for s,v in by.items()}
def ms(vals):
    v=list(vals); return st.mean(v), st.stdev(v)/math.sqrt(len(v))
# pooled over spots where cell exists in both arms
offs=['FREE','VERT','BLOCK','JET','LANE_IS','LANE_OS','QUICK']; defs=['FREE','MAN','BASE_ZONE']
def pooled(arm,off,dfn,key='pts',spots_=None):
    sm=collections.defaultdict(list)
    for sp in spots_ or spots:
        rs=cell.get((arm,sp,off,dfn))
        if not rs: continue
        for s,v in seedmeans(rs,key).items(): sm[s].append(v)
    if not sm: return None
    return ms(sum(v)/len(v) for v in sm.values()), len(next(iter(sm.values())))
print('\nPOINTS PER DRIVE pooled over the five common spots (exclude R-opp20/R-opp10 which lack BASE_ZONE)')
common=[s for s in spots if s not in ('R-opp20','R-opp10')]
for key,lab in [('pts','points'),('ffum','freeze fumbles'),('arrows','arrows'),('fpm','first-play m')]:
    print(f'\n== {lab} ==  rows=offence, cols=defence; OLD | NEW')
    print('off'.ljust(9)+''.join(f'{d:>26}' for d in defs))
    for o in offs:
        line=o.ljust(9)
        for d in defs:
            a=pooled('OLD',o,d,key,common); b=pooled('NEW',o,d,key,common)
            fa=f'{a[0][0]:.2f}±{a[0][1]:.2f}' if a else '   -    '; fb=f'{b[0][0]:.2f}±{b[0][1]:.2f}' if b else '   -    '
            line+=f'{fa:>12} |{fb:>11}'
        print(line)
print('\nPer spot NEW points (FREE/MAN/BASE_ZONE) and OLD for comparison')
for sp in spots:
    print(f'-- {sp}')
    for o in offs:
        out=[]
        for arm in ['OLD','NEW']:
            for d in defs:
                rs=cell.get((arm,sp,o,d))
                out.append(f'{ms(seedmeans(rs,"pts").values())[0]:5.2f}' if rs else '   - ')
        if any(x.strip()!='-' for x in out): print(f'   {o:8} OLD {" ".join(out[:3])}   NEW {" ".join(out[3:])}')
# end reasons
print('\nEND REASONS, shared cells (offence in FREE,VERT,BLOCK,JET), share of drives')
for arm in ['OLD','NEW']:
    c=collections.Counter(r['end'] for r in rows if r['arm']==arm and r['off'] in ('FREE','VERT','BLOCK','JET')); n=sum(c.values())
    print(arm, n, {k:round(v/n,3) for k,v in c.most_common()})
for arm in ['OLD','NEW']:
    rs=[r for r in rows if r['arm']==arm and r['off'] in ('FREE','VERT','BLOCK','JET')]
    n=len(rs); vals=[sum(r[k] for r in rs)/n for k in ['arrows','cfz','ffum','ftov']]+[sum(r['live'] for r in rs)/n/1000]+[sum(r[k] for r in rs)/n for k in ['passes','broken','strips']]
    print(arm,'per drive: arrows %.2f carrier freezes %.2f freeze fumbles %.2f freeze tov %.2f live s %.1f passes %.2f broken %.2f strips %.2f'%tuple(vals))
