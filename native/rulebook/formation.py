"""RB-3.9a PROVISIONAL (owner CANON ruling 18 Nov 2026 evening), native-rb/3 only.

Scrimmage set formation for every scrimmage and snap40 (tosses unchanged):
- Spot: y = 50; x clamped to [SPOT_MIN_X, SPOT_MAX_X] (10 m from either end line; field length 100 m).
- Snapper at the spot: the tackled player if he is an eligible field player of the team, else the
  eligible field player nearest the spot (tie-break by id).
- Designated receiver directly behind on y = 50, RECEIVER_DEPTH_M (5 m; 10 m on snap40).
- Neutral zone from the ball line toward the defense, NEUTRAL_ZONE_M deep (5 m; 20 m on snap40).
  Nobody in it at the snap (RB-3.9 nose-tackle exception withdrawn in RB-3.10).
- RB-3.10 (owner, 18 Nov night): no nose tackle. ALL defenders are outside the neutral zone. The
  tackler (first-tackle scrimmage or its retake) lines up directly across the snapper on y = 50 at the
  near edge of the zone, outside it (interpretation; owner to confirm).
- RB-3.43ab: only the neutral zone is closed before the snap and until the ball travels 5 m or is
  touched. A historical configuration keeps the RB-3.10 blanket hold.
- RB-3.10 receiver: default = the eligible field teammate nearest the receiver spot (tie by id); a team
  may designate any eligible field player (port.receiver_designation[team], a tactic hook).
- RB-3.10/3.12 lane: nobody other than snapper and receiver within `half` of y = 50 from the snapper to 1 m past the
  receiver; half = max(2 m, largest acquisition radius on the field + 1 m) (RB-3.12 E-3).
- RB-3.10 frozen players are unfrozen at the formation, with no thaw buffer and no freeze immunity.
- Offense behind the ball line (at least 1 m); defense outside the neutral zone (0.5 m beyond it).
  Each player keeps his own y; only x moves, by the smallest amount needed.
Placement is procedural (engine), applied once per restart at the end of the step that awarded it.
Log only: 'scrimmage_formation' per formation and 'restart_repeat_report' when the same restart kind
is formed at the same spot 3 times in a row without a change of passive possession (never intervenes).
"""
import math

FIELD_LENGTH = 100.
SPOT_MIN_X, SPOT_MAX_X = 10., FIELD_LENGTH - 10.
RECEIVER_DEPTH_M = {'scrim': 5., 'snap40': 10.}
NEUTRAL_ZONE_M = {'scrim': 5., 'snap40': 20.}
SNAP_HOLD_M = 5.            # RB-3.10: the hold ends when the snap has travelled this far (or on a touch)
LANE_MIN_HALF_WIDTH_M = 2.  # RB-3.10 floor of the clear snap corridor half-width
LANE_EXTRA_M = 1.           # RB-3.12 E-3: corridor half-width = largest acquisition radius on the field + this
LANE_BEYOND_RECEIVER_M = 1. # RB-3.12 E-3: the corridor reaches this far beyond the receiver, away from the line


def acquisition_radius(p):
    """Horizontal radius within which the engine lets a player take the ball: core_src/engine.py acquire():
    hypot(ball - player) <= reach + radius + 0.2 (the hand-and-body reach test). Read from the player."""
    return p.a.reach + p.radius + .2
OFFENSE_BEHIND_M = 1.
DEFENSE_MARGIN_M = .5
WATCHDOG_REPEATS = 3


def blanket_hold(engine):
    hold = getattr(engine, 'rb310_hold', None)
    return bool(hold and not hold.get('neutral_only'))


def neutral_intruder(state, restart, old_positions=None):
    """Return the first field-side crossing, as a fraction of the motion interval."""
    form = restart.rs['formation']
    sign = state.attack_sign(restart.team)
    first = None
    for p in state.players.values():
        if not p.active or p.role == 'archer':
            continue
        defence = p.team != restart.team
        limit = form['zone'] if defence else 0.
        direction = -sign if defence else sign
        edge = form['line_x'] + sign * limit
        finish = direction * (p.x - edge)
        if finish <= .05:
            continue
        start_x = old_positions.get(p.id, (p.x,))[0] if old_positions is not None else p.x
        start = direction * (start_x - edge)
        fraction = 0. if start >= .05 else (.05 - start) / (finish - start)
        candidate = fraction, p.id, 'defence' if defence else 'offence'
        if first is None or candidate < first:
            first = candidate
    return first


def lane_intruder(state, restart):
    form = restart.rs['formation']
    sign = state.attack_sign(restart.team)
    return next((p.id for p in sorted(state.players.values(), key=lambda p: p.id)
                 if p.active and p.team == restart.team and p.role != 'archer'
                 and p.id not in (form['snapper'], form['receiver'])
                 and -form['depth'] - LANE_BEYOND_RECEIVER_M <= sign * (p.x - form['line_x']) <= 0.
                 and 50. - form['lane_half_width'] < p.y < 50. + form['lane_half_width']), None)


def install(co, cfg):
    if cfg.version != 'native-rb/3':
        return
    E = co.engine.Engine

    def eligible_field(s, p, team):
        return p is not None and p.active and p.team == team and p.role == 'field' and p.eligible(s.now)

    def place(self, p, x, y, spots):
        p.x = max(.6, min(FIELD_LENGTH - .6, x)); p.y = y; p.vx = p.vy = 0.; p.target = (p.x, p.y)
        port = getattr(self, 'rb_port', None)
        if port is not None: port.move[p.id] = (p.x, p.y)
        spots[p.id] = (round(p.x, 3), round(p.y, 3))

    def form(self):
        s = self.s; r = s.restart
        if r is None or r.kind not in RECEIVER_DEPTH_M or r.rs.get('formation') or s.phase.value != 'dead':
            return False
        team = r.team; other = s.other(team); sg = s.attack_sign(team)
        x0 = max(SPOT_MIN_X, min(SPOT_MAX_X, r.x)) if r.kind == 'scrim' else r.x
        r.x, r.y = x0, 50.; r.taker_spot = (x0, 50.); s.ball.x, s.ball.y = x0, 50.
        depth, zone = RECEIVER_DEPTH_M[r.kind], NEUTRAL_ZONE_M[r.kind]
        P = s.players
        sid = r.rs.get('snapper')
        if not eligible_field(s, P.get(sid), team):
            pool = [p for p in P.values() if eligible_field(s, p, team)]
            sid = min(pool, key=lambda p: (math.hypot(p.x - x0, p.y - 50.), p.id)).id if pool else None
        r.rs['snapper'] = sid
        rx = x0 - sg * depth
        # RB-3.10: frozen players are unfrozen with no thaw buffer and no immunity
        thawed = []
        for p in sorted(P.values(), key=lambda p: p.id):
            if p.active and p.role != 'archer' and p.frozen(s.now):
                thawed.append(p.id); p.freeze_until = -1; p.immune_until = -1
        # receiver: a team designation (tactic hook) if it names an eligible field player, else nearest
        port = getattr(self, 'rb_port', None); chosen = None; source = 'default_nearest'
        hook = (getattr(port, 'receiver_designation', None) or {}).get(team) if port is not None else None
        if hook is not None:
            want = hook(self.s, r) if callable(hook) else hook
            if want != sid and eligible_field(s, P.get(want), team): chosen, source = want, 'team_designation'
        if chosen is None:
            pool = [p for p in P.values() if eligible_field(s, p, team) and p.id != sid]
            chosen = min(pool, key=lambda p: (math.hypot(p.x - rx, p.y - 50.), p.id)).id if pool else None
        rid = chosen
        tid = r.rs.get('tackler') if r.kind == 'scrim' else None
        tackler = tid if eligible_field(s, P.get(tid), other) else None
        edge = x0 + sg * (zone + DEFENSE_MARGIN_M)
        # RB-3.12 E-3: corridor from the snapper to LANE_BEYOND_RECEIVER_M past the receiver, as wide as the
        # largest acquisition radius of any player on the field plus LANE_EXTRA_M
        half = max([LANE_MIN_HALF_WIDTH_M] + [acquisition_radius(p) + LANE_EXTRA_M for p in P.values() if p.active and p.role != 'archer'])
        a_, b_ = x0, rx - sg * LANE_BEYOND_RECEIVER_M
        lo, hi = min(a_, b_), max(a_, b_)

        def required_spot(p):
            # Single placement path for OPEN and the no-call engine.
            if p.id==sid:
                return x0,50.
            if p.id==rid:
                return rx,50.
            if p.id==tackler:
                return edge,50.
            x,y = p.x,p.y
            if p.team==team:
                if sg*(x-x0)>-OFFENSE_BEHIND_M:
                    x = x0-sg*OFFENSE_BEHIND_M
            elif sg*(x-x0)<zone+DEFENSE_MARGIN_M:
                x = edge
            if lo<=x<=hi and abs(y-50.)<half:
                y = 50.+(half if y>=50. else -half)
            return x,y

        from . import book22
        sheets = port is not None and 'playbook22' in getattr(port,'paired_fixes',())
        layout = {}
        slots = getattr(port, 'tactics', {})
        attacking, defending = slots.get(team), slots.get(other)
        atlas = getattr(port, 'atlas', None)
        mirror = getattr(port, 'play_mirror', 'N')
        formation, alignment = 'BUNCH', 'SET'
        if atlas or attacking or defending:
            attackers = [p.id for p in sorted(P.values(),key=lambda p:p.id) if eligible_field(s,p,team)]
            defenders = {p.id:p.y for p in sorted(P.values(),key=lambda p:p.id) if eligible_field(s,p,other)}
        if atlas:
            calls = atlas.start(self,attackers,defenders,sid,rid,half)
            attacking = defending = None
            if calls:
                (formation, offense, mirror), defence_call = calls
                if sheets:
                    mirror = book22.physical(mirror,sg)
                from .playbook import GRID
                scheme = 'BASE_ZONE' if defence_call[-2]==GRID else defence_call[-2]
                if len(defence_call)==3:
                    alignment = defence_call[0]
                if (formation,offense,alignment,scheme)!=('OPEN','FREE','OPEN','FREE'):
                    attacking, defending = (offense, None), (None, scheme)
        if attacking or defending:
            from .plays import (BASE_ZONE, FORMATIONS, JET_RECEIVER_OFFSET_M, JET_LANE_BUFFER_M, VERT_STOP_M,
                                ZONE_DROP, Play, assignment, base_zone_anchors,
                                defense_positions, setup_positions, zone_anchors)
            goal, radius = s.ends[other], s.keeper_zone_radius
            offense = attacking[0] if attacking else 'FREE'
            scheme = defending[1] if defending else 'FREE'
            if formation=='OPEN':
                lanes = {pid:required_spot(P[pid])[1] for pid in attackers}
            elif sheets:
                sheet = book22.SHEETS[formation]
                wings = [p for p in attackers if p not in (sid,rid)]
                layout = dict(zip(wings,sheet.spots(x0,sg,atlas.pending['mirror']),strict=True))
                lanes = {sid:50.,rid:50.,**{p:y for p,(_,y) in layout.items()}}
            elif attacking:
                layout, lanes = setup_positions(attackers,sid,rid,x0,sg,mirror,formation)
            else:
                lanes = {pid:(50. if pid in (sid,rid) else P[pid].y) for pid in attackers}
            if sheets:
                front,flank,order = book22.check(lanes,sid,rid,alignment)
                atlas.pending.update(resolved_front=front)
                if front in book22.FRONTS:
                    atlas.pending['defence_name'] = front
            marks, anchors = {}, {}
            if defending:
                if alignment=='OPEN':
                    defense = {pid:required_spot(P[pid]) for pid in defenders}
                    _, marks = defense_positions({pid:y for pid,(_,y) in defense.items()},lanes,rid,edge,sg)
                else:
                    defense, marks = defense_positions(defenders,lanes,rid,edge,sg)
                    if 'playbook4' in port.paired_fixes:
                        defense = {pid:(x0+sg*(zone+(4 if mark==rid else 1)),lanes[mark])
                                   for pid,mark in marks.items()}
                    if sheets and front in book22.FRONTS:
                        points = book22.positions(front,flank,x0,sg,abs(goal-x0),zone)
                        defense = {p:points[order.index(mark)] for p,mark in marks.items()}
                    layout.update(defense)
                if scheme in (BASE_ZONE,ZONE_DROP) and abs(goal-x0)<=radius:
                    scheme = 'MAN'
                if scheme == BASE_ZONE:
                    targets = base_zone_anchors(x0+sg*zone,goal,radius)
                    zone_defenders = tuple(pid for pid in defense if marks[pid] not in (sid,rid))
                elif scheme == ZONE_DROP:
                    targets = zone_anchors(edge,goal,radius)
                    zone_defenders = tuple(defense)
                else:
                    zone_defenders = ()
                if zone_defenders:
                    indices = assignment(tuple(defense[pid] for pid in zone_defenders), targets)
                    anchors = {pid:targets[j] for pid,j in zip(zone_defenders,indices,strict=True)}
            # Jobs use the actual restart spots, even if the coach placed nobody.
            job_spots = dict(layout)
            if formation=='OPEN':
                job_spots.update({pid:required_spot(P[pid]) for pid in attackers})
            if alignment=='OPEN':
                job_spots.update(defense)
            rails = ({pid:lanes[pid] for pid in attackers} if offense!='FREE' else {})
            play = port.active_play = Play(r.native_id,team,offense,scheme,marks if scheme!='FREE' else {},anchors,rails,job_spots,
                                           vert_limit=1. if abs(goal-x0)==20. else VERT_STOP_M,
                                           receiver=rid,receiver_spot=(rx,50.))
            if sheets:
                play.front = front
                play.flank = flank
                play.numbers = {p:order.index(mark)+1 for p,mark in marks.items()}
                atlas.pending['labels'] = dict(attack=dict(zip('SR'+book22.LETTERS,order)),
                                               defence={str(n):p for p,n in play.numbers.items()})
            # RB-3.44 (Neon) lane and quick plays, wired by the lead; inert unless the switches are on
            switches = set(getattr(cfg, 'rb333', ()) or ())
            from .plays import (LANE_WIDTH_M, role_slots, assign_lane_jobs, assign_quick_routes, is_lane_play,
                                is_quick_play, lane_center_y)
            if 'lane_plays' in switches and is_lane_play(offense):
                lane_y = lane_center_y(offense, mirror)
                play.lane_call = (x0, lane_y, sg, LANE_WIDTH_M)
                play.lane_jobs = assign_lane_jobs(attackers, sid, rid, job_spots, x0, sg, lane_y)
            if 'quick_game' in switches and is_quick_play(offense):
                play.quick_routes = assign_quick_routes(
                    attackers, sid, rid, job_spots, x0, sg, goal,
                    origin=play.receiver_spot if formation!='BUNCH' else None)
            expanded = 'playbook2' in switches
            if expanded and offense in ('FLOOD','CROSS'):
                from .plays import concept_routes
                slots = role_slots(lanes,sid,rid,mirror)
                if sheets and formation.startswith('36'):
                    slots = wings[:6],wings[6:]
                play.quick_routes = concept_routes(offense, slots, x0, sg, mirror)
            if 'playbook4' in switches:
                from .manual import bind
                bind(play, lanes, sid, rid, mirror, x0, sg, atlas.pending)
            read = expanded and offense == 'READ'
            if 'playbook22_attacks' in switches:
                from .attacks import CARDS,Script
                if offense in CARDS:
                    play.script = Script(atlas.pending,x0,sg,flank)
                    if 'playbook22_designer_v1' in switches or 'open_menu' in switches:
                        play.script.delays = {}
                        play.script.history = {}
                    if 'playbook22_attacks_v2' in switches and offense in ('Stick','Seam'):
                        play.script.recycle=True
                    atlas.pending['owner_manual']['offence']='p'+str(play.script.card.page)
                    read = play.script.card.motion
                    if read:
                        play.offense='READ'  # the established staging and crossing jobs
            if (read or offense == 'JET' and abs(goal-x0) == 10.) and (r.kind == 'scrim' or sheets):
                side = -1 if mirror == 'M' else 1
                strong, _ = role_slots(lanes,sid,rid,mirror)
                if sheets:
                    play.jet = wings[book22.LETTERS.index(sheet.runner)]
                    play.jet_lane = rx-2*sg, 50.+5*side
                    play.motion_record = atlas.pending
                    play.sheet_half = half
                    atlas.pending.update(runner=sheet.runner,staging='cancelled')
                else:
                    play.jet = strong[FORMATIONS[formation]['motion_slot']]
                    play.jet_lane = rx+sg*(-2.5 if read else JET_RECEIVER_OFFSET_M), 50.+side*(half+JET_LANE_BUFFER_M)
                play.jet_origin = layout[play.jet]
                if read and sheets and 'read_staging_stride' in switches:
                    from ..read_handoff import PASSING_SHARE
                    p = self.s.players[play.jet]
                    play.stride_speed = PASSING_SHARE*p.a.maximum_speed
                    play.runway = play.stride_speed**2/(2*p.a.acceleration*(.55+.45*p.fatigue))
                    play.launch_y = 50+side*max(5+play.runway,abs(play.jet_origin[1]-50))
                    atlas.pending.update(runway=play.runway,launch_y=play.launch_y)
                r.clock_runs = True
            elif offense in ('JET','READ','FLOOD','CROSS') and not play.quick_routes:
                play.offense = 'FREE'
                play.rails = {}
        if cfg.neutral_snap_hold:
            self.residence.clear()
            clock = getattr(port, 'reaction_clock', None)
            if clock is not None:
                clock.pending_moves.clear()
        spots = {}
        for p in sorted(P.values(), key=lambda p: p.id):
            if not p.active or p.role == 'archer':
                continue
            if p.id not in layout:
                place(self,p,*required_spot(p),spots)
                continue
            x,y = layout[p.id]
            along = sg * (x - x0)
            if p.team == team:
                along = min(along, -OFFENSE_BEHIND_M)
            else:
                along = max(along, zone + DEFENSE_MARGIN_M)
            x = x0 + sg * along
            if lo <= x <= hi and abs(y - 50.) < half:                         # keep the snap corridor clear
                y = 50. + (half if y >= 50. else -half)
            place(self, p, x, y, spots)
        r.rs['formation'] = dict(snapper=sid, receiver=rid, receiver_xy=(rx, 50.), depth=depth, zone=zone, nose=None, tackler=tackler, lane_half_width=half,
                                 line_x=x0, spots=spots, receiver_source=source)
        self.emit('scrimmage_formation', 'RB-3.10', restart_id=r.native_id, kind=r.kind, reason=r.reason, team=team,
                  spot=[x0, 50.], snapper=sid, receiver=rid, receiver_source=source, receiver_spot=[rx, 50.], nose=None,
                  tackler=tackler, neutral_zone_m=zone, auto_unfrozen=thawed)
        key = (r.kind, team, round(x0, 1)); wd = self.__dict__.setdefault('rb39_watchdog', dict(key=None, n=0, pp=None))
        wd['n'] = wd['n'] + 1 if key == wd['key'] and wd['pp'] == self.possession.pp else 1
        wd['key'], wd['pp'] = key, self.possession.pp
        if wd['n'] == WATCHDOG_REPEATS:
            self.emit('restart_repeat_report', 'RB-3.9-report', kind=r.kind, team=team, spot=[x0, 50.], repeats=wd['n'])
        return True
    E.rb_form_restart = form
    old_release = E.restart_release

    def penalize(self, restart, player, side, rule, phase):
        if phase == 'flight':
            self.rb310_hold = None
            self.s.restart = restart
        self.emit('snap_violation', rule, player=player, side=side, phase=phase,
                  restart_id=restart.native_id)
        self.offside(side)

    def presnap(self):
        r = self.s.restart
        if not cfg.neutral_snap_hold or not r or not r.rs.get('formation'):
            return False
        intruder = neutral_intruder(self.s, r)
        if intruder is None:
            return False
        _, player, side = intruder
        penalize(self, r, player, side, 'R2', 'pre_snap')
        return True

    E.rb_check_presnap = presnap

    def presnap_span(self, span):
        port = getattr(self, 'rb_port', None)
        play = getattr(port, 'active_play', None)
        r = self.s.restart
        if play is None or not play.jet or r is None or play.restart_id != r.native_id:
            return span
        return play.jet_timing_step(self.s.players[play.jet], span)

    E.rb_presnap_span = presnap_span

    def snap_events(self, start_ball, old, span, events):
        hold = getattr(self.e, 'rb310_hold', None)
        if not hold or not hold.get('neutral_only'):
            return []
        # The straight snap travels radially away from its origin until its first touch.
        # Schedule both possible end conditions on the kernel event clock.
        origin = hold['origin']
        before = math.dist(start_ball, origin)
        after = math.dist((self.s.ball.x, self.s.ball.y), origin)
        end = (math.ceil(span * (SNAP_HOLD_M - before) / (after - before))
               if before < SNAP_HOLD_M <= after else None)
        touch = min((span if ev.at is None else ev.at for ev in events
                     if ev.kind in ('acquire', 'touch')), default=math.inf)
        intruder = neutral_intruder(self.s, hold['restart'], old)
        if intruder:
            fraction, player, side = intruder
            at = math.ceil(fraction * span)
            if at < min(touch, end if end is not None else math.inf):
                return [co.types.Event('native_snap_offside', player, data={'side': side}, at=at)]
        if end is not None and end < touch:
            return [co.types.Event('native_snap_distance', at=end)]
        return []

    def resolve_snap_event(self, event):
        hold = getattr(self, 'rb310_hold', None)
        if not hold:
            return
        if event.kind == 'native_snap_offside':
            penalize(self, hold['restart'], event.actor, event.data['side'], 'R2', 'flight')
        else:
            self.rb_hold_step(self.rb_port, trigger='travelled_5m')

    if cfg.neutral_snap_hold:
        match = co.match.Match
        old_advance_ball, old_batch, old_timers = match.advance_ball, E.batch, E.resolve_timers

        def advance_ball(self, span, old_positions):
            hold = getattr(self.e,'rb310_hold',None)
            if not hold or not hold.get('neutral_only'):
                return old_advance_ball(self,span,old_positions)
            start_ball = self.s.ball.x, self.s.ball.y
            events = old_advance_ball(self,span,old_positions)
            return events + snap_events(self,start_ball,old_positions,span,events)

        def batch(self, events):
            outcomes = []
            for event in events:
                if event.kind == 'native_snap_offside':
                    resolve_snap_event(self,event)
                    return
                if event.kind == 'native_snap_distance':
                    resolve_snap_event(self,event)
                else:
                    outcomes.append(event)
            if outcomes:
                return old_batch(self,outcomes)

        def resolve_timers(self):
            hold = getattr(self,'rb310_hold',None)
            if hold and hold.get('neutral_only'):
                self.rb_hold_step(self.rb_port)
            return old_timers(self)

        match.advance_ball, E.batch, E.resolve_timers = advance_ball, batch, resolve_timers

    def restart_release(self, taker, velocity, *a, **kw):
        r = self.s.restart; f = r.rs.get('formation') if r is not None and hasattr(r, 'rs') else None
        if f and cfg.neutral_snap_hold and presnap(self):
            return False
        port = getattr(self, 'rb_port', None)
        play = getattr(port, 'active_play', None)
        coached = play is not None and r is not None and play.restart_id == r.native_id
        if coached and play.jet:
            from .ball_material import path
            receiver = self.s.players[play.receiver]
            material = (cfg.rb321_ball_drag_k,cfg.rb321_ball_bounce_h,
                        cfg.rb321_ball_restitution,cfg.rb321_ball_roll_decel)
            origin = r.x,r.y,self.s.players[taker].hand_height
            flight = path((*origin,*velocity),material,self.s.ball.radius,1.,.005)
            # The snap receiver waits at the designated spot. Use the
            # closest point of the real material trajectory to his hands.
            secure_s = min(flight,key=lambda point: math.dist(point[1:],(*play.receiver_spot,receiver.hand_height)))[0]
            if not play.jet_ready(self.s.players[play.jet],secure_s):
                return False
        if f and cfg.neutral_snap_hold:
            intruder = lane_intruder(self.s, r)
            if intruder is not None:
                penalize(self, r, intruder, 'offence', 'R3', 'initiation')
                return False
        ok = old_release(self, taker, velocity, *a, **kw)
        if ok and coached:
            if play.jet:
                # The designated receiver gets the ordinary intended-pass
                # hands-set signal for the called snap.
                port.m.pass_signal = (play.receiver,r.ready_at if r.ready_at is not None else self.s.now)
            play.on_snap(self)
            if play.offense == 'READ':
                self.emit('planned_mesh','RB-3.49c',carrier=play.receiver,runner=play.jet,
                          forecast_secure_ms=self.s.now+round(secure_s*1000))
        if ok and f:
            self.rb310_hold = dict(origin=(f['line_x'], 50.), restart_id=r.native_id, receiver=f['receiver'], snapper=f['snapper'], receiver_xy=f['receiver_xy'], log_index=len(self.log),
                                   live_ms=self.s.live_ms)
            if cfg.neutral_snap_hold:
                self.residence.clear()
                self.rb310_hold.update(neutral_only=True, restart=r)
            else:
                for p in self.s.players.values():
                    if p.active and p.role != 'archer':
                        p.vx = p.vy = 0.
        return ok
    E.restart_release = restart_release

    def hold_step(self, port, *, trigger=None):
        """RB-3.10 hold: called by the port before each physical step. Pins every player while the
        snap has travelled less than SNAP_HOLD_M and nobody has touched it; then releases both teams."""
        h = getattr(self, 'rb310_hold', None)
        if not h: return False
        s = self.s; b = s.ball
        touched = next((x['event'] for x in self.log[h['log_index']:] if x['event'] in ('touch', 'control', 'keeper_contact', 'contact_rejected')), None)
        travelled = math.hypot(b.x - h['origin'][0], b.y - h['origin'][1])
        why = ('not_live' if s.phase.value != 'live' else 'touch:' + touched if touched else 'carried' if b.carrier
               else 'travelled_5m' if travelled >= SNAP_HOLD_M else None)
        why = trigger or why
        if why:
            self.rb310_hold = None
            if h.get('neutral_only'):
                self.rb343_hold_end_live = s.live_ms
                self.residence.clear()
                if why != 'not_live':
                    from .zone_residence import seed_after_hold
                    seed_after_hold(self)
            play = getattr(port, 'active_play', None)
            if play is not None and play.restart_id==h['restart_id'] and why!='not_live':
                play.start_ms = s.live_ms
                if hasattr(play,'script'):
                    play.script.release = s.now
                    if hasattr(play.script,'delays'):
                        play.script.delays.update({pid:port.decision_interval_ms(pid) for pid in play.script.roles.values()})
                play.update(self,())
            self.emit('snap_hold_released', 'RB-3.10', restart_id=h['restart_id'], trigger=why,
                      travelled_m=round(travelled, 2), hold_live_ms=s.live_ms - h['live_ms'])
            return False
        if h.get('neutral_only'):
            return True
        for p in s.players.values():
            if p.active and p.role != 'archer':
                p.target = (p.x, p.y); port.move[p.id] = (p.x, p.y)
        return True
    E.rb_hold_step = hold_step

