"""Sample-only measurement. Truth is read after decisions, never passed to players."""
from collections import Counter
from math import hypot
from unittest.mock import patch
from contextlib import ExitStack
from native import cognition_rb3 as rb, pass_range
from audit.native.soak import run


def install(d,rosters):
    p=d.port
    e=p.m.e
    state=p.m.s
    skills={a.source_id:dict(a.values) for team in rosters.values() for a in team.athletes}
    ranges={}
    quick=Counter()
    passes=[]
    routes={}
    advance=d.advance
    release=e.release
    def measure(**kw):
        play=getattr(p,'active_play',None)
        if play and hasattr(play,'script') and play.script.name in ('Dagger','Seam') and play.script.snap is not None and not play.attack_ended:
            sc=play.script
            a=state.players[sc.roles['D']]
            row=routes.setdefault(play.restart_id,dict(snap=sc.snap,name=sc.name,D=a.id,path=[],blocks=[]))
            row['path'].append([state.now,sc.sign*(a.x-sc.line),sc.side*(a.y-50),sc.side*a.vy])
        advance(**kw)
    d.advance=measure
    def throw(pid,velocity,kind='pass',*args,**kwargs):
        target=args[0] if args else kwargs.get('target')
        a=state.players.get(target)
        length=hypot(a.x-state.ball.x,a.y-state.ball.y) if a else None
        i=len(e.log)
        r=release(pid,velocity,kind,*args,**kwargs)
        if kind=='pass':
            for j in range(i,len(e.log)):
                ev=e.log[j]
                if ev['event']=='release' and ev['data'].get('kind')=='pass':
                    passes.append(dict(index=j,t=ev['t_ms'],pid=pid,target=target,length=length,complete=False))
        return r
    e.release=throw
    old=rb.pass_value
    allows=pass_range.allows
    def value(v,c,*args,**kwargs):
        ans=old(v,c,*args,**kwargs)
        if ans and not kwargs.get('handoff'):
            who=state.players[v.athlete].native_source_id
            ratings=skills[who]
            row=ranges.setdefault(who,dict(power=ratings['throw_power'],accuracy=ratings['throw_accuracy'],maximum=0,n=0))
            row['maximum']=max(row['maximum'],hypot(v.x-c.x,v.y-c.y))
            row['n']+=1
        return ans
    def test(v,d,*args,**kwargs):
        ans=allows(v,d,*args,**kwargs)
        if kwargs.get('quick') and ans:
            quick['checks']+=1
            quick['over22']+=d>22
        return ans
    def finish():
        for flight in passes:
            for j in range(flight['index']+1,len(e.log)):
                ev=e.log[j]
                if ev['event']=='control':
                    who=ev['data']['player']
                    flight['complete']=who!=flight['pid'] and state.players[who].team==state.players[flight['pid']].team
                    flight.update(control=who,control_ms=ev['t_ms'])
                    break
                if ev['event'] in ('release','restart_release','goal','foul_award','restart_awarded','period_end','boundary'):
                    break
        for ev in e.log:
            if ev['event']=='block_engaged':
                for r in routes.values():
                    if r['snap']<=ev['t_ms']<=r['path'][-1][0] and r['D'] in (ev['data']['blocker'],ev['data']['target']):
                        r['blocks'].append(ev)
        return dict(passes=passes,quick=quick,ranges=ranges,routes=routes)
    stack=ExitStack()
    stack.enter_context(patch.object(rb,'pass_value',value))
    stack.enter_context(patch.object(pass_range,'allows',test))
    return stack,finish


def play(cfg_name,teams,seed,*,book=None):
    cfg,rosters=run.match_inputs(cfg_name,teams,book=book)
    d=run.Build(seed,cfg,rosters).create(record=False)
    d.enable_stats()
    stack,finish=install(d,rosters)
    with stack:
        d.play(None)
    result=d.result()
    from audit.native.rh48 import evidence
    row={k:result[k] for k in ('status','invariants','score','state_hash','trace_hash','config_digest','box_score','play_calls','steps')}
    row.update(observations=finish(),read_handoff=evidence.collect(d.port.m.e.log))
    return row


if __name__=='__main__':
    import sys
    run.play=play
    sys.exit(run.main(sys.argv[1:]))
