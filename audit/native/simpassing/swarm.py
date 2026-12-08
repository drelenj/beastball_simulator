import sys,collections
sys.path.insert(0,'/home/claude/wttf')
from audit.native.lab46.run import SWITCHES
from audit.native.lab43 import run as lab
from audit.native.lab46.contact import ContactObserver
class Cap(ContactObserver):
    def summary(self,rows): self.rows=list(rows); return super().summary(rows)
sw=tuple(SWITCHES['NEW'])+(('target_first',) if sys.argv[1]=='tf' else ())
tot=collections.Counter(); pts=0; ends=collections.Counter()
for mir in lab.MIRRORS:
    for s in range(1,9):
        o=Cap(); r=lab.run('R-50','BLOCK','FREE',mir,s,switches=sw,observer=o)
        pts+=r['drive']['points']; ends[r['drive']['end_reason']]+=1
        for e in o.rows: tot[e['event']]+=1
print(sys.argv[1],'16 drives: points',pts,'handoffs',tot['handoff_complete'],'passes',tot['release'],'tackles',tot['tackle_count'],dict(ends))
