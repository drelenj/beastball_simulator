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
- RB-3.10 hold: nobody moves from the snap until it has travelled SNAP_HOLD_M (5 m) from the spot or
  any player touches it (a dropped or missed catch counts). Applied by the port (see hold_*).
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
        layout = {}
        slots = getattr(port, 'tactics', {})
        attacking, defending = slots.get(team), slots.get(other)
        if attacking or defending:
            from .plays import Play, assignment, defense_positions, setup_positions, zone_anchors
            attackers = [p.id for p in sorted(P.values(),key=lambda p:p.id) if eligible_field(s,p,team)]
            defenders = {p.id:p.y for p in sorted(P.values(),key=lambda p:p.id) if eligible_field(s,p,other)}
            goal, radius = s.ends[other], s.keeper_zone_radius
            offense = attacking[0] if attacking else 'FREE'
            scheme = defending[1] if defending else 'FREE'
            if attacking:
                layout, lanes = setup_positions(attackers,sid,rid,x0,sg,port.play_mirror)
            else:
                lanes = {pid:(50. if pid in (sid,rid) else P[pid].y) for pid in attackers}
            marks, anchors = {}, {}
            if defending:
                defense, marks = defense_positions(defenders,lanes,rid,edge,sg,goal,radius,port.play_mirror)
                layout.update(defense)
                if scheme == 'ZONE' and abs(goal-x0)<=radius:
                    scheme = 'MAN'
                if scheme == 'ZONE':
                    targets = zone_anchors(edge,goal,radius)
                    ids = tuple(defense)
                    indices = assignment(tuple(defense[pid] for pid in ids), targets)
                    anchors = {pid:targets[j] for pid,j in zip(ids,indices,strict=True)}
            rails = ({pid:lanes[pid] for pid in attackers} if offense!='FREE' else {})
            port.active_play = Play(r.native_id,team,offense,scheme,marks if scheme!='FREE' else {},anchors,rails,layout)
        spots = {}
        for p in sorted(P.values(), key=lambda p: p.id):
            if not p.active or p.role == 'archer':
                continue
            if p.id == sid: place(self, p, x0, 50., spots); continue
            if p.id == rid: place(self, p, rx, 50., spots); continue
            if p.id == tackler and p.id not in layout: place(self, p, edge, 50., spots); continue
            if p.id in layout:
                x,y = layout[p.id]
                along = sg * (x - x0)
                if p.team == team:
                    along = min(along, -OFFENSE_BEHIND_M)
                else:
                    along = max(along, zone + DEFENSE_MARGIN_M)
                x = x0 + sg * along
            elif p.team == team: x = x0 - sg * OFFENSE_BEHIND_M if sg * (p.x - x0) > -OFFENSE_BEHIND_M else p.x
            else: x = edge if sg * (p.x - x0) < zone + DEFENSE_MARGIN_M else p.x
            if p.id not in layout:
                y = p.y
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

    def restart_release(self, taker, velocity, *a, **kw):
        r = self.s.restart; f = r.rs.get('formation') if r is not None and hasattr(r, 'rs') else None
        ok = old_release(self, taker, velocity, *a, **kw)
        if ok and f:
            self.rb310_hold = dict(origin=(f['line_x'], 50.), restart_id=r.native_id, receiver=f['receiver'], snapper=f['snapper'], receiver_xy=f['receiver_xy'], log_index=len(self.log),
                                   live_ms=self.s.live_ms)
            for p in self.s.players.values():
                if p.active and p.role != 'archer': p.vx = p.vy = 0.
        return ok
    E.restart_release = restart_release

    def hold_step(self, port):
        """RB-3.10 hold: called by the port before each physical step. Pins every player while the
        snap has travelled less than SNAP_HOLD_M and nobody has touched it; then releases both teams."""
        h = getattr(self, 'rb310_hold', None)
        if not h: return False
        s = self.s; b = s.ball
        touched = next((x['event'] for x in self.log[h['log_index']:] if x['event'] in ('touch', 'control', 'keeper_contact', 'contact_rejected')), None)
        travelled = math.hypot(b.x - h['origin'][0], b.y - h['origin'][1])
        why = ('not_live' if s.phase.value != 'live' else 'touch:' + touched if touched else 'carried' if b.carrier
               else 'travelled_5m' if travelled >= SNAP_HOLD_M else None)
        if why:
            self.rb310_hold = None
            play = getattr(port, 'active_play', None)
            if play is not None and play.restart_id==h['restart_id'] and why!='not_live':
                play.start_ms = s.live_ms
                play.update(self,())
            self.emit('snap_hold_released', 'RB-3.10', restart_id=h['restart_id'], trigger=why,
                      travelled_m=round(travelled, 2), hold_live_ms=s.live_ms - h['live_ms'])
            return False
        for p in s.players.values():
            if p.active and p.role != 'archer':
                p.target = (p.x, p.y); port.move[p.id] = (p.x, p.y)
        return True
    E.rb_hold_step = hold_step

