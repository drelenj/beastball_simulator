"""Coach formation and directive lifecycle. PRISM owns all live movement."""
from dataclasses import dataclass, field
from functools import lru_cache
from math import hypot, sqrt

DURATION_MS = 4000
VERT_STOP_M = 21.
MARGIN_M = 1.
STRONG = (55., 57., 59., 61., 63.)
WEAK = (45., 43., 41., 39.)
OFFENSE = ('FREE', 'VERT', 'BLOCK')
DEFENSE = ('FREE', 'MAN', 'ZONE')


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


def defense_positions(defenders, attack_y, receiver, edge, sign, goal, radius, mirror):
    # Sorting both sides is optimal for summed absolute lateral distance.
    pairs = zip(sorted(defenders,key=lambda p:(defenders[p],p)),
                sorted(attack_y,key=lambda p:(attack_y[p],p==receiver,p)))
    spots, marks = {}, {}
    displaced = []
    for defender, attacker in pairs:
        x = edge + sign * (1.5 if attacker==receiver else 0.)
        y = attack_y[attacker]
        marks[defender] = attacker
        if hypot(x-goal,y-50.) <= radius:
            displaced.append((defender,x,y))
        else:
            spots[defender] = (x,y)
    # On the goal line the neutral edge cuts the forbidden Keeper Zone.
    # Move only conflicting spots laterally and leave a metre for separation.
    for pid,x,y in sorted(displaced,key=lambda row:(-abs(row[2]-50.),row[0])):
        _, lane = outside_zone(x,y,goal,radius + .5,center_side=-1 if mirror=='M' else 1)
        side = 1 if lane>=50. else -1
        while any(hypot(x-a,lane-b)<1. for a,b in spots.values()):
            lane += side
        spots[pid] = (x,lane)
    return spots,marks


def zone_anchors(edge, goal, radius):
    sign = 1 if goal>edge else -1
    inner = goal - sign * (radius + MARGIN_M)
    return tuple(outside_zone(edge + fraction*(inner-edge), 100*(i+.5)/width, goal,radius+MARGIN_M)
                 for fraction,width in ((.25,4),(.5,4),(.75,3)) for i in range(width))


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
    start_ms: int | None = None
    attack_ended: bool = False
    secured: bool = False
    ended: set = field(default_factory=set)

    def update(self, engine, events):
        s = engine.s
        if self.start_ms is None:
            return
        reason = None
        if s.phase.value != 'live' or any(row['event']=='restart_awarded' for row in events):
            reason = 'dead_ball'
        elif engine.possession.pp not in (None,self.attack):
            reason = 'possession_end'
        if reason:
            self.end(engine, reason, self.rails.keys() | self.marks.keys())
            self.attack_ended = True
            return
        self.secured |= s.ball.carrier is not None
        if not self.attack_ended:
            released = any(row['event']=='release' and row['data'].get('kind') in ('pass','shot')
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
                                          if abs(goal-s.players[pid].x)<=VERT_STOP_M))

    def end(self, engine, reason, players):
        for pid in sorted(set(players)-self.ended):
            self.ended.add(pid)
            engine.emit('play_directive_end','RB-3.43',player=pid,restart_id=self.restart_id,reason=reason)

    def directive(self, pid):
        if self.start_ms is None or pid in self.ended:
            return None
        if pid in self.rails and not self.attack_ended:
            return self.offense,None,(self.rails[pid],)
        if pid in self.marks:
            return (self.defense,self.marks[pid],self.anchors.get(pid,self.fallback[pid]))
        return None
