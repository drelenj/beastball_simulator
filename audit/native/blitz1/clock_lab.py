"""Replay the first unheld-ball E1 clock expiry from the seed-1 identity match."""
import gzip
import json
import sys
from math import hypot
from pathlib import Path
from native.oracle.snapshot import Build
from native.nbl_roster import load_nbl_workbook
from .trial import config
from .run import HERE
from .witness import Witness


def run(book,switches, *, fork=False):
    rosters=load_nbl_workbook(book,('Garvian Guardians','Ala Apex'),technical='explicit')
    cfg=config(rosters,() if fork else switches)
    switched_ms=None
    driver=Build(1,cfg,rosters).create(record=False)
    watch=Witness(driver)
    m=driver.port.m
    s=m.s
    clamp=m.native_edge_target
    targets={}
    samples=[]
    def observe(p, aim):
        target=clamp(p,aim)
        targets[p.id]=(s.live_ms,aim,target)
        return target
    m.native_boundary_target=m.native_edge_target=observe
    # Cover the same fixed elapsed game time in either arm, including changed outcomes.
    while not driver.final and driver.port.m.s.live_ms<315000:
        if fork and switched_ms is None and s.live_ms>=305900:
            # Same live state and same PRNG streams through the fixed fork.
            # Change only the experimental locomotion target admission.
            from native.edge_control import install
            driver.port.config=config(rosters,switches)
            install(driver.port)
            clamp=m.native_edge_target
            m.native_boundary_target=m.native_edge_target=observe
            switched_ms=s.live_ms
        driver.advance()
        if 305900<=s.live_ms<=310947 and s.ball.carrier is None:
            actors=sorted((p for p in s.players.values() if p.active and p.role!='archer' and p.eligible(s.now)),
                          key=lambda p:hypot(p.x-s.ball.x,p.y-s.ball.y))[:4]
            sample=[]
            for p in actors:
                intent=getattr(p,'native_intent',None)
                aux=getattr(intent,'auxiliary',None)
                sample.append(dict(id=p.id,gap=hypot(p.x-s.ball.x,p.y-s.ball.y),
                    scoop_radius=p.radius+.65,hand_reach=p.a.reach,role=p.role,
                    kind=getattr(intent,'kind',None),aim=getattr(intent,'aim',None),
                    sub_kind=getattr(aux,'kind',None),sub_target=getattr(aux,'target',None),
                    sub_reason=getattr(aux,'reason',None),motor_target=p.target,
                    edge=targets.get(p.id),position=(p.x,p.y),speed=p.speed))
            samples.append(dict(live_ms=s.live_ms,ball=(s.ball.x,s.ball.y,s.ball.z),closest=sample))
    return dict(seed=1,teams=['Garvian Guardians','Ala Apex'],elapsed_live_ms=driver.port.m.s.live_ms,
                initial_digest=cfg.digest,config_digest=driver.port.config.digest,switched_live_ms=switched_ms,
                events=[dict(event=e['event'],ms=e['t_ms'],live_ms=e['live_ms'],data=e['data']) for e in m.e.log
                        if 305900<=e['live_ms']<=315000 and e['event'] in ('control','restart_awarded')],
                expiries=watch.result['expiries'],retrieval=samples)


if __name__=='__main__':
    flags=[a for a in sys.argv[2:] if a!='--fork']
    result=run(Path(sys.argv[1]),tuple(flags),fork='--fork' in sys.argv)
    name='clock-scenario-'+('fork' if '--fork' in sys.argv else 'on' if flags else 'E1')+'.json.gz'
    (HERE/name).write_bytes(gzip.compress(json.dumps(result).encode(),mtime=0))
    print(name,len(result['expiries']))
