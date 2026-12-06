import sys,json
sys.path.insert(0,'/home/claude/beastball_simulator')
from audit.native.lab43 import run as lab
sw=tuple(x for x in sys.argv[1].split(',') if x)
res=[]
for spot,off,dfn in [('R-50','FREE','MAN'),('R-50','BLOCK','FREE'),('R-opp30','FREE','BASE_ZONE')]:
    for mir in lab.MIRRORS:
        for s in range(1,13):
            r=lab.run(spot,off,dfn,mir,s,switches=sw)
            d=r['drive']; res.append(dict(cell=f'{spot}/{off}/{dfn}',pts=d['points'],passes=d['passes'],end=d['end_reason'],fz=d['freezes']))
json.dump(res,open(f'/tmp/diag/abl-{sys.argv[1] or "none"}.json','w'))
