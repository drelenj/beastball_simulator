# usage: mk.py name table(0/1) quality [extra sed key=val...]
import sys,shutil,math,re,os
n,tab,q=sys.argv[1],int(sys.argv[2]),sys.argv[3]
d='/home/claude/v/'+n; shutil.rmtree(d,ignore_errors=True); shutil.copytree('/home/claude/cxh2/engine/rules',d)
p=d+'/physical-v2.txt'; s=open(p).read(); s=re.sub(r'^quality_ep (.*?) = \S+',lambda m:f'quality_ep {m[1]} = {q}',s,flags=re.M)
for kv in sys.argv[4:]:
    k,v=kv.split('='); L=s.split('\n')
    for i,l in enumerate(L):
        if '=' in l and not l.startswith('#') and k in l.split('=')[0].split():
            a,b=l.split('=',1); vals=b.split('#')[0].split(); vals[a.split().index(k)]=v; L[i]=a+'= '+' '.join(vals)
    s='\n'.join(L)
open(p,'w').write(s)
if tab:
    L=open(d+'/epv-v1.txt').read().split('\n'); out=[L[0]]
    def score(x,c,t,b,ph):  # chance-weighted points of this possession
        D=100-x; lat=[0,8,20][b]; D=math.hypot(D,lat*.6)
        g=5.2*math.exp(-D/38)*[1,.75,.48][c]
        if ph!=0: g*=.93
        if t==1 and False: pass
        return g
    for l in L[1:]:
        if not l.strip(): continue
        ph,c,t,b,i=map(int,l.split()[:5]); x=i*5+2.5
        g=score(x,c,t,b,ph)
        if t==0: g*=math.exp(-(100-x)/45)   # 5 s or less on the clock: only near positions still score
        P=min(.95,g/4.6); after=P*score(40,0,1,0,1)+(1-P)*score(max(40,100-min(100,x+8)) if False else max(10,100-min(90,x+8)),0,1,0,1)
        out.append(f'{ph} {c} {t} {b} {i} {g:.6f} {g-after:.6f}')
    open(d+'/epv-v1.txt','w').write('\n'.join(out)+'\n')
    e=open(d+'/expectations-v1.txt').read().split('\n'); keep=[l for l in e if len(l.split())!=2]; open(d+'/expectations-v1.txt','w').write('\n'.join(keep)+'\n')
