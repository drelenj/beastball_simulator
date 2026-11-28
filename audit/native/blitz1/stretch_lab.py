"""Reproduce the first E1 stretch cluster; witness ball geometry before and after physical operations."""
import gzip
import json
import sys
from pathlib import Path
from native.oracle.snapshot import Build
from native.nbl_roster import load_nbl_workbook
from .trial import config
from .run import HERE


def inspect(book, switches=()):
    teams=('Garvian Guardians','Ala Apex')
    rosters=load_nbl_workbook(book,teams,technical='explicit')
    driver=Build(1,config(rosters,switches),rosters).create(record=False)
    m=driver.port.m
    s,e=m.s,m.e
    records=[]
    def state():
        b=s.ball
        holder=s.players.get(b.carrier)
        return dict(t=s.now,live_ms=s.live_ms,ball=[b.x,b.y,b.z],holder=b.carrier,scoring=b.scoring,
                    body=[holder.x,holder.y] if holder else None,attack=s.attack_goal(holder.team) if holder else None,
                    version=b.version,phase=s.phase.value)
    def near(rec):
        x,y,z=rec['ball']
        return min(abs(x),abs(100-x))<4 and abs(y-50)<5
    def wrap(obj,name):
        original=getattr(obj,name)
        def observed(*args,**kw):
            old=state()
            value=original(*args,**kw)
            new=state()
            if near(old) or near(new):
                if name=='advance_ball':
                    events=[dict(kind=v.kind,at=v.at,data=v.data) for v in value]
                else:
                    events=[]
                if new!=old or events or name=='goal':
                    records.append(dict(operation=name,before=old,after=new,events=events))
            return value
        setattr(obj,name,observed)
    for obj,name in ((m,'advance_ball'),(e,'goal'),(e,'acquire'),(e,'follow_carrier'),(e,'award')):
        wrap(obj,name)
    while not driver.final and s.live_ms<40000:
        driver.advance()
    records.append(dict(committed=[r for r in e.log if 23000<=r['t_ms'] and
                                   (r['event'] in ('control','release','touch','tackle_count','restart_awarded','goal','rb_no_goal',
                                   'stretch_start','stretch_end','stretch_goal','handoff_complete') or 'boundary' in r['event'])]))
    return {'teams':teams,'seed':1,'config':driver.port.config.digest,'switches':switches,'operations':records}


if __name__=='__main__':
    result=inspect(Path(sys.argv[1]),tuple(sys.argv[2:]))
    name='stretch-scenario-'+('on' if sys.argv[2:] else 'E1')+'.json.gz'
    (HERE/name).write_bytes(gzip.compress(json.dumps(result).encode(),mtime=0))
    print(name,len(result['operations']))

