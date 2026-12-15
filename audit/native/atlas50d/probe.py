"""Offline observer. Never feed the truth join back into a menu."""
import gzip
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

from audit.native.soak.run import Build,match_inputs
from native import attack_options as ao
from native.rulebook.attacks import Script

ROOT=Path(__file__).parent
OLD=ROOT.parent/'atlas50c/one/games'


def play(seed):
    cfg,rosters=match_inputs('FINAL4_K10_PC7')
    d=Build(seed,cfg,rosters).create(record=False)
    d.enable_stats()
    p=d.port
    rows=[]
    aims={}
    paths={}
    from audit.native.atlas50d.observe import install
    stack,finish=install(d,rosters)
    advance=d.advance

    def step(**kw):
        play=getattr(p,'active_play',None)
        if play and hasattr(play,'script') and not play.attack_ended:
            for pid in play.script.roles.values():
                a=p.m.s.players[pid]
                paths.setdefault((play.restart_id,pid),[]).append((a.x,a.y))
        advance(**kw)
    d.advance=step
    original=ao.select
    job=Script.job

    def watch_job(s,play,view,*args):
        out=job(s,play,view,*args)
        if out and out[0] in ('QUICK_ROUTE','JET_CROSS'):
            key=play.restart_id,view.athlete
            if aims.get(key)!=out[2]:
                paths[key]=[]
            aims[key]=out[2]
        return out

    def select(*args):
        def observe(frame,event,value):
            if frame.f_code is original.__code__ and event=='return':
                local.update(frame.f_locals)
        local={}
        prev=sys.getprofile()
        sys.setprofile(observe)
        try:
            result=original(*args)
        finally:
            sys.setprofile(prev)
        st=p.m.s
        play=p.active_play
        v=local['view']
        line,sign,side=local['line'],local['sg'],local['side']
        def truth(pid):
            a=st.players[pid]
            return (sign*(a.x-line),side*(a.y-50),sign*a.vx,side*a.vy)
        def target(pid):
            xy=aims.get((play.restart_id,pid))
            return (sign*(xy[0]-line),side*(xy[1]-50)) if xy else None
        def approach(pid):
            key=play.restart_id,pid
            if key not in aims:
                return None
            a=st.players[pid]
            x,y=aims[key]
            dist=min(math.hypot(x-px,y-py) for px,py in paths.get(key,[])+[(a.x,a.y)])
            return dist,a.radius
        t=local['ttc']
        row={k:local[k] for k in ('name','role','age','scan_age','step','kept','seen','marks','can_run','late','pressured')}
        row.update(seed=seed,restart=play.restart_id,now=st.now,ttc=t if math.isfinite(t) else None,
                   release=ao.rb.release_time_s(v),delay=local['delay'],decision=local['record']['attack_read'],
                   true_marks={i:truth(pid) for i,pid in enumerate(local['numbers'],1)},
                   true_attack={k:truth(pid) for k,pid in local['ids'].items()},
                   approach={k:approach(pid) for k,pid in local['ids'].items()},
                   aims={k:target(pid) for k,pid in local['ids'].items()})
        row["seen"][row["role"]]=(*row["seen"][row["role"]][:2],sign*v.body.vx,side*v.body.vy)
        rows.append(row)
        return result

    with stack,patch.object(ao,'select',select),patch.object(Script,'job',watch_job):
        d.play(None)
    r=d.result()
    (ROOT/f"measure-{seed}.json.gz").write_bytes(gzip.compress(json.dumps(finish()).encode(),mtime=0))
    old=json.load(gzip.open(OLD/f'ga-s0{seed}.json.gz'))
    for k in ('score','state_hash','trace_hash','config_digest','play_calls'):
        assert old[k]==json.loads(json.dumps(r[k])),k
    assert len(rows)==sum(len(c['attack_card']['decisions']) for c in old['play_calls'] if 'attack_card' in c)
    (ROOT/f'probe-{seed}.json.gz').write_bytes(gzip.compress(json.dumps(rows,allow_nan=False).encode(),mtime=0))
    print(seed,len(rows),r['trace_hash'],flush=True)


if __name__=='__main__':
    for arg in sys.argv[1:]:
        play(int(arg))
