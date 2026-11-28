"""Read-only event evidence. Capture clock state before award() resets it."""
from collections import deque
from math import hypot


class Witness:
    def __init__(self, driver):
        self.result = {'expiries': [], 'stretches': [], 'passes': [], 'budget': [], 'shots': []}
        port = driver.port
        m, s, e = port.m, port.m.s, port.m.e
        motion = deque()
        ball_motion = deque()
        last_snap = None
        pending = {}
        edge_active = {}
        clamped = {}
        recent_control = {'brake':None, 'turn':None}
        def edge_act(p, brake, turn):
            if p.id == s.ball.carrier:
                edge_active[p.id]=s.live_ms
                if brake:
                    recent_control['brake']=s.live_ms
                if turn:
                    recent_control['turn']=s.live_ms
        m.edge_observer=edge_act
        aim = getattr(m, 'native_edge_target', None)
        if aim:
            def guarded(p, xy):
                target = aim(p, xy)
                if p.id == s.ball.carrier:
                    clamped[p.id] = (s.live_ms, target != xy)
                    row = pending.get(p.id)
                    if row is not None and target != xy:
                        row['clamps_during'].append(dict(t=s.live_ms,requested=xy,admitted=target))
                return target
            if getattr(m,'native_boundary_target',None) is aim:
                m.native_boundary_target = guarded
            m.native_edge_target = guarded
        step = port.step
        def observed_step():
            holder = s.players.get(s.ball.carrier)
            if s.phase == port.types.Phase.LIVE:
                motion.append((s.live_ms, holder.id if holder else None, holder.speed if holder else None))
                if s.possession_ms<=5200:
                    ball=s.ball
                    nearest=min((p for p in s.players.values() if p.active and p.role!='archer' and p.eligible(s.now)),
                                key=lambda p:hypot(p.x-ball.x,p.y-ball.y),default=None)
                    n=None if nearest is None else dict(id=nearest.id,team=nearest.team,
                        xy=[nearest.x,nearest.y],gap=hypot(nearest.x-ball.x,nearest.y-ball.y),
                        target=nearest.target,intent=getattr(getattr(nearest,'native_intent',None),'kind',None),
                        reach=nearest.a.reach,radius=nearest.radius,speed=nearest.speed)
                    ball_motion.append(dict(live_ms=s.live_ms, mode=ball.mode.value, ball=[ball.x,ball.y,ball.z],
                        velocity=[ball.vx,ball.vy,ball.vz],holder=ball.carrier,nearest=n))
                while ball_motion and ball_motion[0]['live_ms'] < s.live_ms-5000:
                    ball_motion.popleft()
            while motion and motion[0][0] < s.live_ms - 5000:
                motion.popleft()
            if pending:
                for pid, row in pending.items():
                    if s.ball.carrier == pid:
                        actor=s.players[pid]
                        plane=s.attack_goal(actor.team)
                        row['motion'].append(dict(elapsed_ms=s.live_ms-row['live_ms'], body_x=actor.x,
                            body_y=actor.y, hand_plane_gap=(plane-s.ball.x)*s.attack_sign(actor.team),
                            hand_y=s.ball.y,hand_z=s.ball.z, heading=list(actor.facing),
                            edge=edge_active.get(pid,-1000)>=s.live_ms-port.config.dt_ms))
            return step()
        port.step = observed_step
        award = e.award
        def observed_award(team, x, y, reason, *args, **kwargs):
            if reason == 'possession_expiry':
                self.result['expiries'].append(dict(live_ms=s.live_ms, period=s.period, tackle=s.tackle_count,
                    phase=s.phase.value, since_scrimmage_ms=None if last_snap is None else s.live_ms-last_snap,
                    ball=[s.ball.x,s.ball.y,s.ball.z], carrier=s.ball.carrier, speeds=list(motion), ball_motion=list(ball_motion),
                    edge_last_5s=any(t>=s.live_ms-5000 for t in edge_active.values()),
                    brake_last_5s=recent_control['brake'] is not None and recent_control['brake']>=s.live_ms-5000,
                    turn_last_5s=recent_control['turn'] is not None and recent_control['turn']>=s.live_ms-5000))
            return award(team,x,y,reason,*args,**kwargs)
        e.award = observed_award
        emit = e.emit
        def observed_emit(event, rule, **data):
            nonlocal last_snap
            if event == 'restart_release' and getattr(s.restart,'kind',None) != 'toss':
                # restart object may already be closed. Join to award by public ID.
                if data.get('restart_id') in scrimmages:
                    last_snap = s.live_ms
            if event == 'restart_awarded' and data.get('kind') != 'toss':
                scrimmages.add(data.get('restart_id'))
            if event == 'stretch_start':
                pid=data['carrier']
                p=s.players[pid]
                request=port.rb318.requests.get(pid)
                defenders=[hypot(p.x-q.x,p.y-q.y) for q in s.players.values()
                           if q.active and q.team!=p.team and q.role!='archer']
                tick, clamp=clamped.get(pid,(-1000,False))
                row=dict(player=pid, live_ms=s.live_ms, distance=abs(s.attack_goal(p.team)-p.x),
                         y=p.y,hand_height=p.hand_height,reach=p.a.reach,heading=list(p.facing),motion=[],clamps_during=[],
                         intent_aim=request[0].aim if request else None,ball_handling=p.a.ball_handling,ball=[s.ball.x,s.ball.y,s.ball.z],
                         vx=p.vx,vy=p.vy,direction=s.attack_sign(p.team), speed=p.speed,defender=min(defenders,default=None),
                         edge_active=edge_active.get(pid,-1000)>=s.live_ms-port.config.dt_ms,
                         motor_aim_clamped=clamp and tick>=s.live_ms-port.config.dt_ms,outcome='open')
                self.result['stretches'].append(row)
                pending[pid]=row
            if event in ('stretch_end','stretch_goal'):
                pid=data.get('carrier') or data.get('player')
                row=pending.get(pid)
                if row is not None and row['outcome']!='goal':
                    row['outcome']='goal' if event=='stretch_goal' else data.get('reason','ended')
                    if event=='stretch_end':
                        row['end_holder']=s.ball.carrier
                        row['end_intent']=getattr(getattr(s.players[pid],'native_intent',None),'kind',None)
                    pending.pop(pid,None)
            if event == 'release' and data.get('kind')=='shot':
                shooter=s.players[data['player']]
                k=next((q for q in s.players.values() if q.active and q.team!=shooter.team and q.role=='keeper'),None)
                if k:
                    self.result['shots'].append(dict(id=len(e.log)+1, keeper=k.id, x=k.x,y=k.y,speed=k.speed,
                        set_speed=k.a.braking*.4 if 'universal_set_speed' in port.config.rb333 else m.assume['keeper_set_mps'],
                        goal_x=s.attack_goal(shooter.team),
                        distance=hypot(s.attack_goal(shooter.team)-shooter.x,50-shooter.y)))
            if event == 'release' and data.get('kind')=='pass' and data.get('velocity'):
                self.result['passes'].append([data['player'][0],hypot(*data['velocity'])])
            if event in ('blitz_arrow_inert','blitz_freeze_charge','archery_target_diagnosis','rb_arrow_forfeited','arrow_release','freeze','arrow_inert','rb_quota_reset','period_end'):
                self.result['budget'].append(dict(event=event,period=s.period,remaining_ms=s.game_ms,data=data,
                    balances={side:e.rb.remaining(side) for side in 'AB'}))
            return emit(event,rule,**data)
        scrimmages=set()
        e.emit=observed_emit


def adjudicate_shots(log, shots, cfg, radius):
    """Use the RB331 flight terminators, touched-by-Keeper credit and on-target projection."""
    from audit.native.rb331.events import INTERVAL_ENDS, shot_on_target
    by_id = {r['id']:r for r in shots}
    flight = None
    touched = False
    def close(won=False):
        if flight is None:
            return
        release,row = flight
        on_target = won or shot_on_target(release['ball'],release['data']['velocity'],row['goal_x'],cfg,radius)
        row.update(on_target=on_target, goal=won, keeper_touch=touched, save=on_target and touched and not won)
    for event in log:
        kind,data=event['event'],event['data']
        if flight and kind in ('control','touch','keeper_contact') and data.get('player')==flight[1]['keeper']:
            touched=True
        if kind in ('control','release','restart_release','strip',*INTERVAL_ENDS):
            won = bool(flight and kind=='goal' and data['team']==flight[0]['data']['player'].split(':')[0])
            close(won)
            flight = (event,by_id[event['id']]) if event['id'] in by_id and kind=='release' else None
            touched=False
    close()
