"""Coach formation and directive lifecycle. PRISM owns all live movement.

RB-3.44 additions (each gated by config switch, default OFF):
- `lane_plays`: LANE / LANE_IS / LANE_OS / LANE_IW / LANE_OW run-lane plays
  with geometric one-to-one seal, lead and double-team assignments.
- `quick_game`: QUICK play with short timed 3-8 m routes into space away
  from defenders converging on the ball.
"""
from dataclasses import dataclass, field
from functools import lru_cache
from math import dist, hypot, sqrt

from .playbook import (BASE_ZONE, DURATION_MS, FORMATIONS, LANE_OFFSETS_M,
                       QUICK_WINDOW_MS, STRONG, VERT_STOP_M, WEAK, ZONE_DROP)
MARGIN_M = 1.
JET_RECEIVER_OFFSET_M = 1.
JET_LANE_BUFFER_M = .5
JET_STAGING_TOLERANCE_M = .2
JET_RELEASE_TOLERANCE_M = .06
JET_TIMING_WINDOW_M = 4.
JET_TIMING_STEP_MS = 10
JET_TOSS_LIMIT_S = .35
JET_TOSS_AIM_S = .24
JET_CLEARANCE_PAD_S = .12
JET_RUN_THROUGH_M = 2.5
OFFENSE = ('FREE', 'VERT', 'BLOCK')
DEFENSE = ('FREE', 'MAN', BASE_ZONE)

# RB-3.44 Run Lanes: lateral offset from snap spot (y=50) before mirror flip.
LANE_WIDTH_M = 4.0
LANE_LEAD_DEPTH_M = 10.0
LANE_OFFENSES = tuple(LANE_OFFSETS_M)

# RB-3.44 Quick Passing Game: short timed routes (3-8 m) breaking away from ball swarm.
QUICK_OFFENSE = 'QUICK'
QUICK_ROUTE_DEPTH_M = (4.5, 6.5, 5.5, 7.5)
QUICK_ROUTE_BREAK_M = (4.0, -4.0, 6.0, -6.0)


def is_lane_play(name):
    return name in LANE_OFFSETS_M


def is_quick_play(name):
    return name == QUICK_OFFENSE


def lane_center_y(offense, mirror='N'):
    """Called lane centre y (m) on the 0..100 m field, respecting mirror."""
    offset = LANE_OFFSETS_M.get(offense, 4.0)
    if mirror == 'M':
        offset = -offset
    return max(6.0, min(94.0, 50.0 + offset))


def assign_lane_jobs(attackers, snapper, receiver, spots, line_x, sign, lane_y):
    """Assign geometric seal, lead and double-team jobs one-to-one (no positions).

    Returns dict[pid -> (job, (lane_x, lane_y, sign, edge_sign))]:
    - 2 attackers closest to (line_x, lane_y) -> LANE_LEAD (lead upfield through lane)
    - Remaining attackers on the inside/outside of lane_y -> LANE_SEAL_IN / LANE_SEAL_OUT
    - The two interior blockers closest to (line_x, lane_y) on opposite edges may
      coordinate as LANE_DOUBLE on the single most dangerous interior threat.
    """
    elig = sorted(p for p in attackers if p not in (snapper, receiver))
    if not elig:
        return {}
    by_lane = sorted(elig, key=lambda pid: (abs(spots.get(pid, (line_x, 50.))[1] - lane_y), pid))
    leads = set(by_lane[:min(2, len(by_lane))])
    rest = [pid for pid in by_lane if pid not in leads]
    # Pick 2 interior sealers closest to the lane centre as double-team pair if available.
    doubles = set(rest[:2]) if len(rest) >= 4 else set()
    jobs = {}
    inside_dir = -1.0 if lane_y >= 50.0 else 1.0  # Direction toward midfield (inside edge)
    for pid in elig:
        py = spots.get(pid, (line_x, 50.0))[1]
        if pid in leads:
            jobs[pid] = ('LANE_LEAD', (round(line_x, 3), round(lane_y, 3), float(sign), 0.0))
        elif pid in doubles:
            edge = 1.0 if (py - lane_y) * inside_dir >= 0.0 else -1.0
            jobs[pid] = ('LANE_DOUBLE', (round(line_x, 3), round(lane_y, 3), float(sign), edge))
        else:
            is_inside = (py - lane_y) * inside_dir >= 0.0
            job = 'LANE_SEAL_IN' if is_inside else 'LANE_SEAL_OUT'
            edge = 1.0 if is_inside else -1.0
            jobs[pid] = (job, (round(line_x, 3), round(lane_y, 3), float(sign), edge))
    return jobs


def assign_quick_routes(attackers, snapper, receiver, spots, line_x, sign, goal_x, radius=20.0, *, origin=None):
    """Assign short 3-8 m timed routes breaking into space away from the ball swarm.

    4 outer attackers run QUICK_ROUTE waypoints; remaining non-carrier attackers
    protect the snap receiver (BLOCK). Deterministic and position-free.
    """
    elig = sorted(p for p in attackers if p not in (snapper, receiver))
    if not elig:
        return {}
    # Pick the 4 widest attackers from y=50 to break into quick space; interior players block.
    by_width = sorted(elig, key=lambda pid: (-abs(spots.get(pid, (line_x, 50.))[1] - 50.0), pid))
    if origin is not None:
        # Wide and OPEN sets can start beyond the quick-pass envelope.
        # Prefer the widest slots in range of the receiver at the snap.
        from native.play_options import QUICK_MAX_DIST_M
        by_width.sort(key=lambda pid:dist(origin,spots[pid])>QUICK_MAX_DIST_M)
    route_runners = by_width[:4]
    routes = {}
    for idx, pid in enumerate(route_runners):
        px, py = spots.get(pid, (line_x - sign, 50.0))
        depth = QUICK_ROUTE_DEPTH_M[idx % len(QUICK_ROUTE_DEPTH_M)]
        # Break away from centreline (away from the converging ball swarm)
        outward = 1.0 if py >= 50.0 else -1.0
        brk = abs(QUICK_ROUTE_BREAK_M[idx % len(QUICK_ROUTE_BREAK_M)]) * outward
        tx = max(3.0, min(97.0, line_x + sign * depth))
        ty = max(4.0, min(96.0, py + brk))
        tx, ty = outside_zone(tx, ty, goal_x, radius + MARGIN_M, center_side=int(outward))
        routes[pid] = (round(tx, 3), round(ty, 3))
    return routes


def role_slots(lanes, snapper, receiver, mirror):
    # Rank the actual nine rails, including coincident rails in OPEN.
    # S1..S5 and W1..W4 are inside-to-outside on the authored sets.
    side = -1 if mirror=='M' else 1
    ids = sorted((p for p in lanes if p not in (snapper,receiver)),
                 key=lambda p:(side*(lanes[p]-50.),p))
    return tuple(ids[4:]), tuple(reversed(ids[:4]))


def concept_routes(name, slots, line, sign, mirror):
    # Coordinates are (depth from the line, offset toward strength).
    # The near-goal version flattens the routes before the end line.
    side = -1 if mirror=='M' else 1
    strong, weak = slots
    routes = ({strong[-3]:(12,18), strong[-2]:(7,23), strong[-1]:(2,28)} if name=='FLOOD' else
              {strong[0]:(3,-8), weak[0]:(6,8), strong[-1]:(12,17), weak[-1]:(12,-17)})
    return {pid:(min(98.,max(2.,line+sign*depth)),50.+side*y)
            for pid,(depth,y) in routes.items()}


@lru_cache(maxsize=256)
def assignment(spots, anchors):
    """Minimize total Euclidean travel, breaking ties by anchor order."""
    distances = tuple(tuple(hypot(x-a, y-b) for a,b in anchors) for x,y in spots)

    @lru_cache(maxsize=None)
    def solve(used):
        row = used.bit_count()
        if row == len(spots):
            return 0., ()
        best = None
        for j, distance in enumerate(distances[row]):
            if used & (1 << j):
                continue
            cost, tail = solve(used | (1 << j))
            trial = distance + cost, (j, *tail)
            if best is None or trial < best:
                best = trial
        return best
    return solve(0)[1]


def outside_zone(x, y, goal, radius, *, center_side=1):
    """Keep x when possible so a projected setup spot never crosses the line."""
    depth = abs(goal-x)
    if hypot(depth,y-50.) < radius:
        side = center_side if y==50. else 1 if y>50. else -1
        y = 50. + side * sqrt(max(0.,radius*radius-depth*depth))
    return x,y


def setup_positions(attackers, snapper, receiver, line, sign, mirror, formation='BUNCH'):
    spots = {}
    spec = FORMATIONS[formation]
    lanes = spec['strong'] + spec['weak']
    if mirror == 'M':
        lanes = tuple(100.-y for y in lanes)
    for pid, y in zip((p for p in attackers if p not in (snapper,receiver)),lanes):
        spots[pid] = (line-sign*spec['behind_m'],y)
    attack_y = {pid:spots.get(pid,(line,50.))[1] for pid in attackers}
    return spots, attack_y


def defense_positions(defenders, attack_y, receiver, edge, sign):
    # Sorting both sides is optimal for summed absolute lateral distance.
    pairs = zip(sorted(defenders,key=lambda p:(defenders[p],p)),
                sorted(attack_y,key=lambda p:(attack_y[p],p==receiver,p)))
    spots, marks = {}, {}
    for defender, attacker in pairs:
        x = edge + sign * (1.5 if attacker==receiver else 0.)
        spots[defender] = (x,attack_y[attacker])
        marks[defender] = attacker
    return spots,marks


def zone_anchors(edge, goal, radius):
    sign = 1 if goal>edge else -1
    inner = goal - sign * (radius + MARGIN_M)
    return tuple(outside_zone(edge + fraction*(inner-edge), 100*(i+.5)/width, goal,radius+MARGIN_M)
                 for fraction,width in ((.25,4),(.5,4),(.75,3)) for i in range(width))


def base_zone_anchors(edge, goal, radius):
    sign = 1 if goal>edge else -1
    inner = goal - sign * (radius + MARGIN_M)
    return tuple(outside_zone(edge + fraction*(inner-edge), y, goal,radius+MARGIN_M)
                 for fraction in (.25,.5,.75) for y in (16.7,50.,83.3))


@dataclass
class Play:
    restart_id: str
    attack: str
    offense: str
    defense: str
    marks: dict
    anchors: dict
    rails: dict
    fallback: dict
    vert_limit: float = VERT_STOP_M
    jet: str | None = None
    receiver: str | None = None
    receiver_spot: tuple | None = None
    snap_in_flight: bool = False
    jet_lane: tuple | None = None
    jet_origin: tuple | None = None
    jet_last_pos: tuple | None = None
    jet_motion_m: float = 0.
    jet_stage: str = 'set'
    exchange_kind: str | None = None
    exchange_release_ms: int | None = None
    exchange_origin: tuple | None = None
    observed_to: int | None = None
    jet_first_x: float | None = None
    jet_furthest_x: float | None = None
    start_ms: int | None = None
    attack_ended: bool = False
    secured: bool = False
    ended: set = field(default_factory=set)
    # RB-3.44 optional lane / quick-game fields (empty when switches are OFF)
    lane_call: tuple | None = None            # (line_x, lane_y, sign, width_m)
    lane_jobs: dict = field(default_factory=dict)
    quick_routes: dict = field(default_factory=dict)

    def jet_ready(self, player, secure_s):
        x,y = self.jet_lane
        side = 1 if y > 50. else -1
        # Release when the moving runner is one snap flight from y=50.
        # Keep the snap corridor clear even if a slower runner is short.
        offset = side*(player.y-50.)
        speed = -side*player.vy
        clearance = abs(y-50.)
        # Let the snap get past the runner's extended hands before he
        # reaches the centreline. The bodies can be level while his hands
        # remain on the approach side at the receiver's secure instant.
        if hasattr(self,'stride_speed'):
            forecast = min(player.a.maximum_speed,speed+player.a.acceleration*(.55+.45*player.fatigue)*secure_s)
            if speed<=0 or forecast<self.stride_speed:
                return False
        if hasattr(self,'motion_record'):
            return (self.jet_stage=='staging' and abs(player.x-x)<=JET_STAGING_TOLERANCE_M
                    and abs(offset-clearance)<=JET_RELEASE_TOLERANCE_M)
        desired = max(clearance,speed*(secure_s+JET_CLEARANCE_PAD_S))
        return (self.jet_stage == 'staging' and speed > 0.
                and (self.offense == 'READ' or abs(player.x-x) <= JET_STAGING_TOLERANCE_M)
                and clearance-JET_RELEASE_TOLERANCE_M <= offset <= desired+JET_RELEASE_TOLERANCE_M)

    def jet_timing_step(self, player, span):
        if self.jet_stage == 'staging' and abs(player.y-self.jet_lane[1]) <= JET_TIMING_WINDOW_M:
            return min(span, JET_TIMING_STEP_MS)
        return span

    def cross_aim(self):
        x, y = self.jet_lane
        if self.offense == 'READ':
            sign = 1 if self.receiver_spot[0] > x else -1
            # Run from 2.5 m behind the receiver to 2.5 m beyond
            # and through the mesh. The aim stays behind scrimmage.
            return x+5.*sign, 50. - (3. if y>50. else -3.)
        return x, 50. - (JET_RUN_THROUGH_M if y > 50. else -JET_RUN_THROUGH_M)

    def presnap(self, pid):
        if pid == self.jet:
            depth_x, _ = self.jet_lane
            if self.jet_stage == 'set':
                aim = depth_x, getattr(self,'launch_y',self.jet_origin[1])
            elif hasattr(self,'stride_speed'):
                aim = depth_x, self.cross_aim()[1]
            elif hasattr(self,'motion_record'):
                aim = self.jet_lane
            else:
                aim = self.cross_aim()
            return 'JET_MOTION', None, aim
        if self.marks.get(pid) == self.jet and self.defense == 'MAN':
            return 'JET_FOLLOW', self.jet, self.fallback[pid]
        return None

    def track_motion(self, player):
        x,y = self.jet_last_pos or self.jet_origin
        self.jet_motion_m += hypot(player.x-x,player.y-y)
        self.jet_last_pos = player.x,player.y

    def on_snap(self, engine):
        self.snap_in_flight = self.receiver is not None
        if hasattr(self,'script'):
            self.script.snap=engine.s.now
        if not self.jet:
            return
        p = engine.s.players[self.jet]
        self.track_motion(p)
        if hasattr(self,'motion_record'):
            self.motion_record.update(staging='staged', snap_xy=[p.x,p.y])
        self.jet_stage = 'snap'
        engine.emit('jet_snap','RB-3.43ab',restart_id=self.restart_id,jet=self.jet,
                    motion_m=self.jet_motion_m,
                    position=[p.x,p.y],speed=p.speed,lane_clearance_m=(abs(p.y-50.)-self.sheet_half if hasattr(self,'sheet_half')
                        else abs(p.y-50.)-abs(self.jet_lane[1]-50.)+JET_LANE_BUFFER_M))

    def exchange_event(self, engine, outcome, row, *, kind=None, **extra):
        runner = engine.s.players[self.jet]
        distance = 0. if self.exchange_origin is None else dist(self.exchange_origin,row['ball'])
        flight = 0 if self.exchange_release_ms is None else row['t_ms']-self.exchange_release_ms
        engine.emit('jet_exchange','RB-3.43d',restart_id=self.restart_id,outcome=outcome,
                    kind=self.exchange_kind if kind is None else kind,runner_speed_mps=runner.speed,
                    flight_ms=flight,flight_m=distance,**extra)

    def update_jet(self, engine, events):
        s = engine.s
        toss_delivery = False
        for row in events:
            event, data = row['event'], row['data']
            if event == 'prism_delivery' and data.get('player') == self.receiver:
                toss_delivery = data.get('technique') == 'jet_toss'
            if self.jet_stage == 'snap' and event == 'control':
                if data.get('player') == self.receiver:
                    receiver, runner = (s.players[pid] for pid in (self.receiver,self.jet))
                    sign = s.attack_sign(self.attack)
                    engine.emit('jet_snap_secure','RB-3.43d',restart_id=self.restart_id,
                                runner_speed_mps=runner.speed,forward_m=sign*(runner.x-receiver.x),
                                lateral_m=runner.y-receiver.y,secure_ms=row['t_ms'])
                    # A receiver who feels his own catch may act on the already
                    # called exchange without waiting for a new deliberation cycle.
                    if self.offense == 'READ':
                        from native.read_handoff import stride
                        speed,past = stride(runner.vx,runner.vy,receiver.vx,receiver.vy)
                        engine.emit('planned_meet','RB-3.49c',runner=self.jet,carrier=self.receiver,
                                    secure_ms=row['t_ms'],scheduled_read_ms=s.now,
                                    speed_mps=speed,speed_share=speed/runner.a.maximum_speed,
                                    forward_mps=sign*runner.vx,relative_share=past/runner.a.maximum_speed)
                    engine.rb_port.reflex_pending[self.receiver] = (row['t_ms']-1,'jet_snap_secure')
                else:
                    self.jet_stage = 'freelance'
                    self.exchange_event(engine,'snap_other_control',row,player=data.get('player'))
            elif self.jet_stage == 'snap' and event == 'planned_read':
                if data['choice'] != 'give':
                    self.jet_stage = 'freelance'
                    if data['choice'] == 'keep':
                        self.jet = None
                        self.offense = 'BLOCK'
                        return
            elif self.jet_stage == 'snap' and event == 'play_directive_decision' and data.get('job') == 'JET_EXCHANGE':
                if not data['chosen']:
                    self.jet_stage = 'freelance'
                    self.exchange_event(engine,'fallback',row,offered=data['offered'])
            elif self.jet_stage == 'snap' and event == 'handoff_start' and data.get('giver') == self.receiver:
                self.exchange_kind = 'handoff'
                self.jet_stage = 'exchange'
                self.exchange_event(engine,'attempted',row)
            elif self.jet_stage == 'snap' and event == 'release' and data.get('player') == self.receiver:
                if toss_delivery and data.get('kind') == 'pass' and data.get('target') == self.jet:
                    self.exchange_kind = 'toss'
                    self.jet_stage = 'exchange'
                    self.exchange_release_ms, self.exchange_origin = row['t_ms'], tuple(row['ball'])
                    self.exchange_event(engine,'attempted',row)
                else:
                    self.jet_stage = 'freelance'
                    self.exchange_event(engine,'fallback',row,reason='ball_released_before_exchange')
            elif self.jet_stage in ('snap','exchange') and event in ('jet_exchange_rejected','planned_rejected') and data.get('player') == self.receiver:
                self.jet_stage = 'freelance'
                self.exchange_event(engine,'fallback',row,reason=data['reason'])
            elif self.jet_stage == 'exchange':
                if self.exchange_kind == 'handoff' and event in ('handoff_complete','handoff_fumble'):
                    outcome = 'completed' if event == 'handoff_complete' else 'dropped'
                elif self.exchange_kind == 'toss' and event == 'control':
                    player = data['player']
                    timely = row['t_ms']-self.exchange_release_ms <= JET_TOSS_LIMIT_S*1000
                    outcome = ('completed' if timely and player == self.jet else
                               'intercepted' if s.players[player].team != self.attack else 'dropped')
                elif self.exchange_kind == 'toss' and event in ('boundary','restart_awarded','touch'):
                    outcome = 'dropped'
                else:
                    continue
                self.jet_stage = 'carry' if outcome == 'completed' else 'freelance'
                self.exchange_event(engine,outcome,row)
                if outcome == 'completed':
                    self.start_ms = row['live_ms']
                    self.jet_first_x = self.jet_furthest_x = row['ball'][0]
            if self.jet_stage == 'carry' and (event in ('restart_awarded','goal','tackle_count','boundary')
                    or event == 'release' and data.get('player') == self.jet
                    or event == 'control' and data.get('player') != self.jet):
                self.end_jet(engine, event, row['ball'][0])
        if (self.jet_stage == 'exchange' and self.exchange_kind == 'toss'
                and s.now-self.exchange_release_ms >= JET_TOSS_LIMIT_S*1000):
            self.jet_stage = 'freelance'
            self.exchange_event(engine,'dropped',dict(t_ms=s.now,ball=(s.ball.x,s.ball.y,s.ball.z)),
                                reason='no_control_within_stride')
        if self.jet_stage == 'carry':
            if s.ball.carrier != self.jet:
                self.end_jet(engine, 'loose', s.players[self.jet].x)
            else:
                self.update_jet_distance(s, s.players[self.jet].x)

    def update_jet_distance(self, state, x):
        if state.attack_sign(self.attack)*(x-self.jet_furthest_x) > 0:
            self.jet_furthest_x = x

    def end_jet(self, engine, outcome, x):
        self.update_jet_distance(engine.s, x)
        sign = engine.s.attack_sign(self.attack)
        engine.emit('jet_carry','RB-3.43ab',restart_id=self.restart_id,outcome=outcome,
                    metres=sign*(x-self.jet_first_x),max_metres=sign*(self.jet_furthest_x-self.jet_first_x))
        self.jet_stage = 'freelance'

    def update(self, engine, events):
        s = engine.s
        if self.snap_in_flight and (s.phase.value != 'live' or s.ball.mode.value != 'passed'
                or any(row['event'] in ('control', 'touch', 'release') for row in events)):
            self.snap_in_flight = False
        if self.start_ms is None:
            if self.jet and s.restart is not None and s.restart.native_id == self.restart_id:
                player = s.players[self.jet]
                self.track_motion(player)
                if (self.jet_stage == 'set' and abs(player.x-self.jet_lane[0]) <= JET_STAGING_TOLERANCE_M
                        and abs(player.vx) <= JET_STAGING_TOLERANCE_M
                        and (not hasattr(self,'stride_speed') or
                             abs(player.y-self.launch_y)<=JET_STAGING_TOLERANCE_M and
                             abs(player.vy)<=JET_STAGING_TOLERANCE_M)):
                    self.jet_stage = 'staging'
                    self.motion_started_ms = s.now
                if hasattr(self,'motion_record') and (s.possession_ms<=JET_TIMING_STEP_MS or
                       s.now-getattr(self,'motion_started_ms',s.now)>=DURATION_MS):
                    if hasattr(self,'script'):
                        self.script.stop(self,engine,'late_motion')
                    self.motion_record['fallbacks']['offence']='late_motion'
                    self.motion_record['offence']=(self.motion_record['formation'],'FREE',self.motion_record['mirror'])
                    self.motion_record['offence_name']=self.motion_record['display_formation']+' Free'
                    self.jet = None
                    self.offense = 'FREE'
                    self.rails = {}
            return
        if hasattr(self,'script') and not self.attack_ended:
            self.script.update(self,engine,events)
            if not self.attack_ended:
                return
        if self.jet:
            self.update_jet(engine, events)
        reason = None
        if s.phase.value != 'live' or any(row['event']=='restart_awarded' for row in events):
            reason = 'dead_ball'
        elif engine.possession.pp not in (None,self.attack):
            reason = 'possession_end'
        if reason:
            self.end(engine, reason, self.rails.keys() | self.marks.keys() | self.lane_jobs.keys() | self.quick_routes.keys())
            self.attack_ended = True
            return
        if self.jet and self.jet_stage != 'carry':
            if self.jet_stage == 'freelance':
                self.end(engine, 'jet_play_end', self.rails)
            return
        self.secured |= s.ball.carrier is not None
        if not self.attack_ended:
            # A restart release starts protection. A later ordinary pass or
            # shot ends it. For JET, the shovel itself cannot end protection.
            released = any(row['event']=='release' and row['data'].get('kind') in ('pass','shot')
                           and (not self.jet or row['data'].get('player') == self.jet)
                           for row in events)
            end = ('release' if released else
                   'loose' if not s.ball.carrier and (self.secured or s.ball.mode.value=='loose') else
                   'timeout' if s.live_ms-self.start_ms>=DURATION_MS else None)
            if end:
                self.end(engine,end,self.rails.keys() | self.lane_jobs.keys() | self.quick_routes.keys())
                self.attack_ended = True
        if self.offense=='VERT' and not self.attack_ended:
            goal = s.attack_goal(self.attack)
            self.end(engine,'vert_limit',(pid for pid in self.rails
                                          if abs(goal-s.players[pid].x)<=self.vert_limit))

    def end(self, engine, reason, players):
        for pid in sorted(set(players)-self.ended):
            self.ended.add(pid)
            engine.emit('play_directive_end','RB-3.43',player=pid,restart_id=self.restart_id,reason=reason)

    def directive(self, pid, carrier=None):
        if self.jet and self.jet_stage in ('snap', 'exchange'):
            if pid == self.jet and carrier != self.jet:
                return 'JET_CROSS', None, self.cross_aim()
            if pid == self.receiver and self.jet_stage == 'snap':
                if carrier == pid:
                    return ('READ_EXCHANGE' if self.offense=='READ' else 'JET_EXCHANGE'), self.jet, ()
                if self.snap_in_flight:
                    return 'JET_RECEIVE', self.jet, self.receiver_spot
        if pid in self.ended:
            return None
        # RB-3.44 Run Lanes: carrier receives LANE_CARRY; off-ball blockers receive seal/lead/double.
        if not self.attack_ended and self.lane_call is not None:
            if pid == carrier:
                return 'LANE_CARRY', None, self.lane_call
            if pid in self.lane_jobs and pid != carrier:
                if self.snap_in_flight or self.start_ms is not None:
                    job, spec = self.lane_jobs[pid]
                    return job, None, spec
        # RB-3.44 Quick Passing Game: carrier receives QUICK_READ; route runners receive QUICK_ROUTE.
        if not self.attack_ended and self.quick_routes:
            if pid == carrier:
                return 'QUICK_READ', None, tuple(sorted(self.quick_routes))
            if pid in self.quick_routes and (self.snap_in_flight or self.start_ms is not None):
                return 'QUICK_ROUTE', None, self.quick_routes[pid]
            if pid in self.rails and pid != carrier and (self.snap_in_flight or self.start_ms is not None):
                return 'BLOCK', self.receiver if self.snap_in_flight else None, self.receiver_spot or ()
        if not self.attack_ended and pid in self.rails and pid != carrier:
            if self.jet:
                if pid not in (self.jet,self.receiver) and self.jet_stage in ('snap','exchange'):
                    return 'BLOCK',self.receiver,self.receiver_spot
                if self.jet_stage == 'carry':
                    return 'BLOCK',self.jet,()
            elif self.offense == 'BLOCK' and self.snap_in_flight and pid != self.receiver:
                return 'BLOCK',self.receiver,self.receiver_spot
            elif self.start_ms is not None and not (self.offense == 'BLOCK' and self.snap_in_flight):
                return self.offense,None,(self.rails[pid],self.vert_limit)
        if self.start_ms is None and not (self.defense == BASE_ZONE and self.snap_in_flight):
            return None
        if pid in self.anchors:
            mark = self.marks[pid] if self.defense == ZONE_DROP else None
            return 'ZONE',mark,self.anchors[pid]
        if pid in self.marks:
            return 'MAN',self.marks[pid],self.fallback[pid]
        return None
