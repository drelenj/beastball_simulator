"""Choice observer, independent of engine switches. Separate decision and resolution streams."""
import gzip,json,sys,time
from math import hypot
from pathlib import Path
from unittest.mock import patch
from native import cognition as C, cognition_rb3 as rb, prism_core as pc, paired_policy as pp
from native.ladder import pass_target
from audit.native.soak import run
from audit.native.atlas50d.observe import install
from audit.native.rh48 import evidence
ROOT=Path(__file__).parent

def predicates(v,b):
    opp=pp.opponents(v,b.tracks)
    hold=not rb.is_pressured(v,opp) and v.own_control_ms is not None and v.own_control_ms<600
    bad=b.own_feedback[-1][1] if b.own_feedback else ''
    for t in b.tracks:
        if t.team!=v.team or t.entity==v.athlete or t.role=='archer': continue
        d=hypot(t.x-v.x,t.y-v.y)
        speed=pass_target(v,t.entity,d)
        margin=pp.arrival_clearance(v,(t.x,t.y),speed,1.6,opp)
        age=v.delivered_ms-t.captured_ms
        failed=[]
        if age>b.max_track_age_ms: failed.append('stale')
        if d<3: failed.append('short')
        if d>30: failed.append('long')
        if margin<0: failed.append('lane')
        if rb.rb319_has(v,'A4') and rb.pass_exit_s(v,t,speed)<rb.PASS_EXIT_MIN_S: failed.append('miss_line')
        if hold and ((t.x-v.x)*v.attack_sign<rb.COMMIT_GAIN_M or margin<rb.COMMIT_CLEAR_M):failed.append('commit')
        if bad.endswith(':pass') and bad.startswith(('rejected','interrupted','release_failed')):failed.append(bad)
        if not C.in_own_zone(v.team,v.x,v.y,v) and C.in_own_zone(v.team,t.x,t.y,v):failed.append('zone')
        yield [t.entity,age,round(d,4),round(speed,4),round(margin,4),failed]

def play(arm,seed):
    dest=ROOT/arm
    dest.mkdir(exist_ok=True)
    cfg='FINAL4_K10_'+('ATLAS_' if arm.startswith('EB') else '')+arm
    config,teams=run.match_inputs(cfg)
    d=run.Build(seed,config,teams).create(record=False)
    d.enable_stats()
    p=d.port
    stack,finish=install(d,teams)
    decide=C.decide
    choose=pc.Menu.choose
    count=0
    menus=[]
    actors=set()
    shots=[]
    release=p.m.e.release
    def witness(pid,velocity,kind='pass',*args,**kwargs):
        s=p.m.s
        if kind=='shot':
            start=len(p.m.e.log)
            actual=(s.ball.x,s.ball.y,s.ball.z)
            result=release(pid,velocity,kind,*args,**kwargs)
            if any(e['event']=='release' for e in p.m.e.log[start:]):
                shots.append((s.now,pid,actual,velocity))
            return result
        return release(pid,velocity,kind,*args,**kwargs)
    p.m.e.release=witness
    def rank(menu,name,options,**kw):
        winner=choose(menu,name,options,**kw)
        if name in ('carrier','passing','finishing','restart','read'):
            menus.append([name,winner.label,[[o.label,o.intent.kind,o.intent.target,o.intent.aim,o.intent.speed,
                round(r[2],6),round(r[3],6),'scripted' if o.label.startswith('play:') else
                'restart' if name=='restart' else 'ordinary' if name=='carrier' and not o.label.startswith('contact:') else 'specialist']
                for o,r in zip(options,menu.records[-1]['options'])]])
        else:
            menus.append([name,winner.label,[[x[0],round(x[2],5),round(x[3],5)] for x in menu.records[-1]['options']]])
        return winner
    def observe(v,b,**kw):
        nonlocal count
        menus.clear()
        i,r=decide(v,b,**kw)
        count+=1
        actors.add(v.athlete)
        carrier=any(x[0]=='carrier' for x in menus)
        play=getattr(p,'active_play',None)
        extra=None
        if carrier or v.restart and i.kind=="restart_pass" and v.body:
            extra=dict(height=v.body.height,material=v.ball_material,
                       sign=v.attack_sign,team=v.team,max_age=b.max_track_age_ms,
                       frozen=[p for p,k in v.status_indicators if k=='red'],
                       target_xy=[[t.entity,t.x,t.y,t.vx,t.vy] for t in b.tracks if t.team==v.team],
                       plan=r.get('planned_read'),restart=v.restart and r.get('options'),pos=(v.x,v.y),capacity=v.max_throw_speed,age=v.own_control_ms,feedback=b.own_feedback,
                       targets=list(predicates(v,b)),card=r.get('attack_read'),search=r.get('flight_search'),
                       goal=hypot(100-v.own_goal_x-v.x,50-v.y),job=v.play_directive and v.play_directive[0])
        row=[v.delivered_ms,v.athlete,getattr(play,'restart_id',None),i.kind,i.target,i.aim,i.speed,
             i.intent_id,menus,extra]
        stream.write(json.dumps(row,separators=(',',':'))+'\n')
        return i,r
    start=time.monotonic()
    with stack,gzip.open(dest/f'{seed}.choices.gz','wt',compresslevel=3) as stream,patch.object(C,'decide',observe),patch.object(pc.Menu,'choose',rank):
        d.play(None)
    wall=time.monotonic()-start
    result=d.result()
    row={k:result[k] for k in ('status','invariants','score','state_hash','trace_hash','config_digest','box_score','play_calls','steps')}
    row.update(seed=seed,config=cfg,wall=wall,shots=shots,decisions=count,players=len(actors),obs=finish(),
               read_handoff=evidence.collect(p.m.e.log),outcomes=[(x.command_id,x.status,x.resolved_ms) for x in p.outcomes],
               official=[e for e in p.m.e.log if e['event'] in ('release','control','boundary','goal','foul','foul_award','restart_awarded','handoff_start','handoff_complete','snap_violation','tackle_count')])
    if arm=='PC7':
        old=json.load(gzip.open(ROOT.parent.parent/f'atlas50c/one/games/ga-s0{seed}.json.gz'))
        for k in ('state_hash','trace_hash','score','config_digest','play_calls'):
            assert old[k]==json.loads(json.dumps(row[k])),k
    with gzip.open(dest/f'{seed}.json.gz','wt') as out:
        json.dump(row,out)
    print(arm,seed,count,wall,result['score'],result['trace_hash'],flush=True)

if __name__=='__main__':
    play(sys.argv[1],int(sys.argv[2]))
