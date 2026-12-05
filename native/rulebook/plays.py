"""Coach formation and directive lifecycle. PRISM owns all live movement."""
from dataclasses import dataclass, field
from functools import lru_cache
from math import dist, hypot, sqrt

DURATION_MS = 4000
VERT_STOP_M = 21.
MARGIN_M = 1.
STRONG = (55., 57., 59., 61., 63.)
WEAK = (45., 43., 41., 39.)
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
BASE_ZONE = 'BASE_ZONE'
ZONE_DROP = 'ZONE_DROP'
DEFENSE = ('FREE', 'MAN', BASE_ZONE)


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


def setup_positions(attackers, snapper, receiver, line, sign, mirror):
    spots = {}
    lanes = STRONG + WEAK
    if mirror == 'M':
        lanes = tuple(100.-y for y in lanes)
    for pid, y in zip((p for p in attackers if p not in (snapper,receiver)),lanes):
        spots[pid] = (line-sign,y)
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
        desired = max(clearance,speed*(secure_s+JET_CLEARANCE_PAD_S))
        return (self.jet_stage == 'staging' and speed > 0. and abs(player.x-x) <= JET_STAGING_TOLERANCE_M
                and clearance-JET_RELEASE_TOLERANCE_M <= offset <= desired+JET_RELEASE_TOLERANCE_M)

    def jet_timing_step(self, player, span):
        if self.jet_stage == 'staging' and abs(player.y-self.jet_lane[1]) <= JET_TIMING_WINDOW_M:
            return min(span, JET_TIMING_STEP_MS)
        return span

    def cross_aim(self):
        x, y = self.jet_lane
        return x, 50. - (JET_RUN_THROUGH_M if y > 50. else -JET_RUN_THROUGH_M)

    def presnap(self, pid):
        if pid == self.jet:
            depth_x, _ = self.jet_lane
            if self.jet_stage == 'set':
                aim = depth_x, self.jet_origin[1]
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
        if not self.jet:
            return
        p = engine.s.players[self.jet]
        self.track_motion(p)
        self.jet_stage = 'snap'
        engine.emit('jet_snap','RB-3.43ab',restart_id=self.restart_id,jet=self.jet,
                    motion_m=self.jet_motion_m,
                    position=[p.x,p.y],speed=p.speed,lane_clearance_m=abs(p.y-50.)-abs(self.jet_lane[1]-50.)+JET_LANE_BUFFER_M)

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
                    engine.rb_port.reflex_pending[self.receiver] = (row['t_ms']-1,'jet_snap_secure')
                else:
                    self.jet_stage = 'freelance'
                    self.exchange_event(engine,'snap_other_control',row,player=data.get('player'))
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
            elif self.jet_stage in ('snap','exchange') and event == 'jet_exchange_rejected' and data.get('player') == self.receiver:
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
                        and abs(player.vx) <= JET_STAGING_TOLERANCE_M):
                    self.jet_stage = 'staging'
            return
        if self.jet:
            self.update_jet(engine, events)
        reason = None
        if s.phase.value != 'live' or any(row['event']=='restart_awarded' for row in events):
            reason = 'dead_ball'
        elif engine.possession.pp not in (None,self.attack):
            reason = 'possession_end'
        if reason:
            self.end(engine, reason, self.rails.keys() | self.marks.keys())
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
                self.end(engine,end,self.rails)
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
                    return 'JET_EXCHANGE', self.jet, ()
                if self.snap_in_flight:
                    return 'JET_RECEIVE', self.jet, self.receiver_spot
        if pid in self.ended:
            return None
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
