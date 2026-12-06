import sys,json,gzip,collections,pickle
sys.path.insert(0,'/home/claude/beastball_simulator')
from audit.native.lab46.run import SWITCHES
from audit.native.lab46.contact import ContactObserver
from audit.native.lab43 import run as lab
class Cap(ContactObserver):
    def summary(self,rows):
        self.rows=list(rows); return super().summary(rows)
spot,off,dfn,arm=sys.argv[1:5]; seeds=range(1,int(sys.argv[5])+1)
out=[]
for mir in lab.MIRRORS:
    for s in seeds:
        o=Cap(); r=lab.run(spot,off,dfn,mir,s,switches=SWITCHES[arm],observer=o)
        out.append(dict(mir=mir,seed=s,drive=r['drive'],rows=o.rows))
pickle.dump(out,open(f'/tmp/diag/{spot}-{off}-{dfn}-{arm}.pkl','wb'))
c=collections.Counter(e['event'] for d in out for e in d['rows'])
print(arm,len(out),'drives; points',sum(d['drive']['points'] for d in out)); print(c.most_common(60))
