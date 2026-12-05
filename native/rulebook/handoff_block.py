"""RB/3.17 motor execution and RB/3.44 sustained blocking physics.

Installed only for the enabled RB/3 profile. All RB/3.44 physics changes are
gated behind the `sustained_block` switch (default OFF); when OFF, behaviour
and hashes are byte-identical to RB/3.17.
"""
from native.rulebook.formation import blanket_hold
from math import dist, exp, hypot

from native.cognition import MotorCommand


HANDOFF_MS = 150
def handoff_delay_ms(ball_handling):
    return round(HANDOFF_MS * (1.35 - .5 * ball_handling))


CONTACT_EPS_M = 1e-6  # Same geometric tolerance as C3 body contact.
APPROACH_OVERLAP_M = .08  # C3 locomotion's existing near-target deadband.

# ------------------------------------------------ RB-3.44 sustained block physics
# Canon: 35 N/kg push-force standard; legal off-ball contact is pushing,
# stabbing, leverage and body position — never gripping or pulling.
PUSH_FORCE_N_PER_KG = 35.0
SUSTAINED_REACH_SLACK_M = .35     # Arm-extension hand-fighting envelope to initiate
SUSTAINED_HOLD_SLACK_M = .55      # Max separation while hands stay in legal push contact
SUSTAINED_MIN_LEVERAGE = .20      # Minimum cos(angle) on protected side to hold leverage
SUSTAINED_MAX_MS = 2500           # Ceiling on a single continuous block commitment
STALEMATE_LOW_RATIO = .45         # Force ratio band [0.45, 0.55] = stalemate hold
STALEMATE_HIGH_RATIO = .55
STALEMATE_DAMP_PER_S = 14.0       # Exponential damping of inward velocity in stalemate
DOUBLE_TEAM_CAP = 1.85            # Diminishing returns cap on stacked blockers
DRIVE_BACK_EVENT_M = .50          # Outward displacement threshold for block_drive_back
MIRROR_WINDOW_S = .24             # Lateral mirroring window: turning * window * skill
SHED_CLEARANCE_FRAC = .85         # Lateral displacement / (r_b + r_t) to clear shoulder
SHED_BURST_MPS = 2.5              # Clean tangent separation speed on successful shed
BALANCE_SHOVE_ACCEL = 8.5         # Net drive-back accel (m/s^2) above which balance loads
BALANCE_SHOVE_RATE = .55          # Balance load per second per m/s^2 excess shove


def sustained_enabled(config):
    return bool(getattr(config, 'sustained_block', False)
                or 'sustained_block' in getattr(config, 'rb333', ()))


def unit(dx, dy):
    length = hypot(dx, dy)
    return (dx / length, dy / length) if length else (0., 0.)


def block_power(player):
    """Legacy block-force strength, with fatigue and sqrt mass scaling."""
    a = player.a
    return a.strength * a.blocking * (a.mass / 220.) ** .5 * (.5 + .5 * player.fatigue)


def block_impedance(blocker, target, leverage):
    """Fraction of positive normal propulsion absorbed, bounded by one."""
    power = block_power(blocker)
    total = power + block_power(target)
    return leverage * power / total if total else 0.


def push_force_n(player):
    """Universal off-ball pushing force (N) from canon 35 N/kg standard.

    Applies identically to every athlete (blocker or defender) using only
    mass, Strength, Blocking, Balance and fatigue — no position constants.
    """
    a = player.a
    return (PUSH_FORCE_N_PER_KG * a.mass
            * (.45 + .55 * a.strength)
            * (.50 + .50 * a.blocking)
            * (.60 + .40 * player.fatigue)
            * (.75 + .25 * a.balance))


def mirror_speed_mps(blocker):
    """Maximum lateral speed (m/s) a blocker can mirror without losing the edge."""
    a = blocker.a
    return (a.turning * MIRROR_WINDOW_S
            * (.55 + .45 * a.agility)
            * (.60 + .40 * a.blocking)
            * (.65 + .35 * blocker.fatigue))


def defender_shed_speed_mps(target):
    """Defender's lateral shedding burst capacity from Agility, speed and fatigue."""
    a = target.a
    return (a.turning * MIRROR_WINDOW_S
            * (.45 + .70 * a.agility)
            * (.65 + .35 * target.fatigue))


class HandoffBlock:
    def __init__(self, port):
        self.port = port
        self.match = port.m
        self.state = self.match.s
        self.engine = self.match.e
        self.blocks = {}
        self.last_handoff = {}        # RB-3.20b: receiver id -> (giver id, time); read as the receiver's own memory
        self.engaged = {}
        self.sustained = {}           # RB-3.44: (blocker_id, target_id) -> engagement physics state
        self.shed_cooldown = {}       # RB-3.44: (blocker_id, target_id) -> until_ms
        self.drive = self.match.c3_desired
        self.match.c3_desired = self.drive_with_blocks
        self.complete_match = self.engine.complete
        self.engine.complete = self.finish

    def finish(self, *args, **kwargs):
        self.close_engagements({})
        return self.complete_match(*args, **kwargs)

    def actor_ready(self, player):
        return self.engine.eligible(player) and player.posture != 'grounded'

    def handoff_reason(self, giver, receiver):
        s, p, e = self.state, self.port, self.engine
        if blanket_hold(e):
            return 'snap_hold'
        if s.phase not in (p.types.Phase.LIVE, p.types.Phase.PENALTY) or s.ball.carrier != giver.id:
            return 'not_live_carrier'
        if receiver is None or receiver is giver or receiver.team != giver.team:
            return 'not_teammate'
        if not (self.actor_ready(giver) and self.actor_ready(receiver)) or not e.rb_can_enter(receiver):
            return 'ineligible_hands'
        return None

    def block_reason(self, blocker, target):
        s, e = self.state, self.engine
        if blanket_hold(e):
            return 'snap_hold'
        if s.phase != self.port.types.Phase.LIVE:
            return 'not_live'
        if target is None or target.team == blocker.team or target.role != 'field':
            return 'not_opposing_field'
        if s.ball.carrier in (blocker.id, target.id):
            return 'carrier'
        if blocker.posture != 'upright' or target.posture != 'upright':
            return 'not_upright'
        if target.frozen(s.now):
            return 'frozen_obstacle'
        legal, reason = e.contact_legal(blocker, target, 'block', reach=False)
        return None if legal else reason

    def submit(self, actor, intent):
        p, s = self.port, self.state
        target = s.players.get(intent.target)
        if intent.kind == 'handoff':
            reason = self.handoff_reason(actor, target)
            if actor.id in p.pending:
                reason = reason or 'resource_busy'
            release = s.now + handoff_delay_ms(actor.a.ball_handling)
            resource = 'ball'
        else:
            reason = self.block_reason(actor, target)
            if intent.aim is None or not all(0 <= coordinate <= 100 for coordinate in intent.aim):
                reason = reason or 'missing_protected_point'
            release = None
            resource = 'locomotion'
        if reason:
            return {'status': 'rejected', 'reason': reason}
        command = MotorCommand(intent.intent_id + '/command', intent, s.now, release, resource)
        p.command_log.append(command)
        if intent.kind == 'handoff':
            p.pending[actor.id] = dict(cmd=command, due=release, period=s.period, version=s.ball.version)
            self.engine.emit('handoff_start', 'RB-3.17', giver=actor.id, receiver=target.id,
                             command_id=command.command_id, due_ms=release)
        else:
            self.blocks[actor.id] = (intent, s.period)
        return {'status': 'accepted', 'command': command}

    def execute_handoff(self, giver, pending):
        p, s, e = self.port, self.state, self.engine
        command = pending['cmd']
        receiver = s.players.get(command.intent.target)
        reason = self.handoff_reason(giver, receiver)
        if reason or s.ball.version != pending['version']:
            p.resolve(giver.id, 'rejected_' + (reason or 'control_changed'))
            return
        first = (giver.x, giver.y, giver.hand_height)
        second = (receiver.x, receiver.y, receiver.hand_height)
        reach = giver.a.reach + receiver.a.reach
        ball = s.ball
        gap = dist(first, second)
        if gap > reach + ball.radius:  # one ball radius of shared contact slack
            p.resolve(giver.id, 'rejected_out_of_reach')
            return
        fraction = giver.a.reach / reach
        point = tuple(a + fraction * (b - a) for a, b in zip(first, second))
        speed = dist((giver.vx, giver.vy, giver.vz), (receiver.vx, receiver.vy, receiver.vz))
        energy = .5 * self.match.assume['ball_mass_kg'] * speed ** 2
        miss = max(0., gap - reach) / ball.radius
        capacity = self.match.native_catch_capacity(receiver.a.catching, miss)
        from native.ladder import catch_exponent
        exponent = catch_exponent(getattr(p.config, 'rb333', ()))
        secure = 1 / (1 + (energy / capacity) ** exponent) if capacity > 1e-9 else 0.
        data = dict(giver=giver.id, receiver=receiver.id, command_id=command.command_id,
                    relative_hand_mps=speed, secure_probability=secure, point=point)
        if self.match.rng['ball'].random() < secure:
            # Reuse committed control, including possession, dribble and
            # Keeper bookkeeping. No release or flight event is emitted.
            saved = vars(ball).copy()
            previous_inside = e.possession.carry_inside
            own_zone = s.own_zone(giver.team)
            zone_entry = (e.zone(ball.x, ball.y) != own_zone and e.zone(receiver.x, receiver.y) == own_zone)
            if zone_entry:
                # This is a deliberate exchange into the zone, not a
                # running carrier crossing. Let the exchange commit, then
                # award the ordinary ZR-T restart without a flight event.
                e.possession.carry_inside = True
            ball.carrier = ball.last_releaser = None
            ball.x, ball.y, ball.z = point
            if not e.acquire(receiver.id):
                vars(ball).clear()
                vars(ball).update(saved)
                e.possession.carry_inside = previous_inside
                p.resolve(giver.id, 'rejected_acquisition')
                return
            self.match.c3_reconcile()
            e.emit('handoff_complete', 'RB-3.17', **data)
            self.last_handoff[receiver.id] = (giver.id, s.now)
            p.resolve(giver.id, 'handoff_complete')
            if zone_entry:
                e.emit('handoff_zone_entry', 'ZR-T', giver=giver.id, receiver=receiver.id)
                e.award(s.other(giver.team), ball.x, ball.y, 'ZR-T', fresh=True, normalize=False)
        else:
            ball.carrier = ball.last_releaser = ball.intended = None
            ball.mode = p.types.BallMode.LOOSE
            ball.x, ball.y, ball.z = point
            ball.vx = (giver.vx + receiver.vx) / 2
            ball.vy = (giver.vy + receiver.vy) / 2
            ball.vz = 0.
            ball.last_touch = giver.team
            ball.scoring = False
            ball.rb_release_team = ball.rb_release_band = None
            ball.version += 1
            ball.course_time = s.now
            self.match.c3_reconcile()
            e.emit('handoff_fumble', 'RB-3.17', **data)
            e.native_sync()
            p.resolve(giver.id, 'handoff_fumble')

    def relationship(self, blocker, target, point):
        """Target-to-blocker normal and its alignment with the protected side."""
        nx, ny = unit(blocker.x - target.x, blocker.y - target.y)
        px, py = unit(point[0] - target.x, point[1] - target.y)
        leverage = max(0., nx * px + ny * py)
        radius = (blocker.radius + target.radius) * self.match.assume['body_radius_scale']
        gap = hypot(blocker.x - target.x, blocker.y - target.y)
        if sustained_enabled(self.port.config):
            key = (blocker.id, target.id)
            if self.shed_cooldown.get(key, -1) > self.state.now:
                return nx, ny, 0.
            already = key in self.engaged
            slack = SUSTAINED_HOLD_SLACK_M if already else SUSTAINED_REACH_SLACK_M
            between = (blocker.x - point[0]) * px + (blocker.y - point[1]) * py <= radius + slack
            if gap > radius + slack or not between or leverage < SUSTAINED_MIN_LEVERAGE:
                leverage = 0.
            return nx, ny, leverage
        separating = (blocker.vx - target.vx) * nx + (blocker.vy - target.vy) * ny
        between = (blocker.x - point[0]) * px + (blocker.y - point[1]) * py <= CONTACT_EPS_M
        if gap > radius + CONTACT_EPS_M or not between or separating > CONTACT_EPS_M:
            leverage = 0.
        return nx, ny, leverage

    def current(self, actor_id, request):
        intent, period = request
        s = self.state
        actor, target = s.players[actor_id], s.players[intent.target]
        if sustained_enabled(self.port.config):
            key = (actor_id, intent.target)
            limit = SUSTAINED_MAX_MS if key in self.engaged else self.port.config.decision_ms
            if (s.period != period or s.now - intent.decided_ms >= limit or
                    getattr(actor, 'native_intent', None) is not intent or self.block_reason(actor, target)):
                return None
            return actor, target, intent
        if (s.period != period or s.now - intent.decided_ms >= self.port.config.decision_ms or
                getattr(actor, 'native_intent', None) is not intent or self.block_reason(actor, target)):
            return None
        return actor, target, intent

    def update_blocks(self, steer=True):
        s, e, p = self.state, self.engine, self.port
        if e.final_seq is not None:
            return
        use_sustained = sustained_enabled(p.config)
        now = {}
        for actor_id, request in sorted(self.blocks.items()):
            active = self.current(actor_id, request)
            if active is None:
                if getattr(s.players[actor_id], 'native_intent', None) is request[0]:
                    p.move[actor_id] = (s.players[actor_id].x, s.players[actor_id].y)
                if steer:
                    del self.blocks[actor_id]
                continue
            actor, target, intent = active
            if steer:
                nx, ny = unit(intent.aim[0] - target.x, intent.aim[1] - target.y)
                radius = (actor.radius + target.radius) * self.match.assume['body_radius_scale']
                if use_sustained and (actor.id, target.id) in self.engaged:
                    # Drive through the defender's frame along -n while staying on the protected side.
                    offset = max(0., radius - 3 * APPROACH_OVERLAP_M)
                else:
                    offset = max(0., radius - 2 * APPROACH_OVERLAP_M)
                x, y = target.x + nx * offset, target.y + ny * offset
                hold = getattr(e, 'rb310_hold', None)
                play = getattr(p, 'active_play', None)
                if hold and hold.get('neutral_only') and play and play.restart_id == hold['restart_id']:
                    restart = hold['restart']
                    sign = s.attack_sign(restart.team)
                    edge = restart.x
                    if actor.team != restart.team:
                        edge += sign * restart.rs['formation']['zone']
                        sign = -sign
                    x = edge - sign * max(.5, sign * (edge - x))
                p.move[actor.id] = (max(.6, min(99.4, x)), max(.6, min(99.4, y)))
            nx, ny, leverage = self.relationship(actor, target, intent.aim)
            if leverage > 0:
                key = actor.id, target.id
                now[key] = self.engaged.get(key, s.live_ms)
                if key not in self.engaged:
                    if use_sustained:
                        self.sustained[key] = dict(
                            shed_m=0., drive_m=0., drove_back=False,
                            origin=(target.x, target.y), normal=(nx, ny), outcome='stalemate'
                        )
                    e.emit('block_engaged', 'RB-3.17', blocker=actor.id, target=target.id,
                           intent_id=intent.intent_id)
        self.close_engagements(now)

    def close_engagements(self, now):
        for blocker, target in sorted(self.engaged.keys() - now.keys()):
            state = self.sustained.pop((blocker, target), None)
            extra = {}
            if state is not None:
                extra = dict(outcome=state['outcome'], drive_back_m=round(state['drive_m'], 3))
            self.engine.emit('block_shed', 'RB-3.17', blocker=blocker, target=target,
                             duration_ms=self.state.live_ms - self.engaged[blocker, target], **extra)
        self.engaged = now

    def _drive_sustained(self, target, dt, live, carrier):
        """RB-3.44 pushing contest (no gripping/pulling): stalemate, drive-back, or agile shed."""
        s = self.state
        contenders = []
        for actor_id, request in sorted(self.blocks.items()):
            if request[0].target != target.id:
                continue
            active = self.current(actor_id, request)
            if active is None:
                continue
            actor, _, intent = active
            nx, ny, leverage = self.relationship(actor, target, intent.aim)
            if leverage <= 0.:
                continue
            contenders.append((actor, intent, nx, ny, leverage))
        if not contenders:
            return

        # Combine normal vectors weighted by effective push force (handles 1v1 and double-teams).
        f_blk_raw = 0.
        nx_sum = ny_sum = 0.
        lead_actor, lead_intent, lead_nx, lead_ny, lead_lev = contenders[0]
        best_f = -1.
        for actor, intent, nx, ny, leverage in contenders:
            f_i = push_force_n(actor) * leverage
            f_blk_raw += f_i
            nx_sum += nx * f_i
            ny_sum += ny * f_i
            if f_i > best_f:
                best_f = f_i
                lead_actor, lead_intent, lead_nx, lead_ny, lead_lev = actor, intent, nx, ny, leverage

        nx, ny = unit(nx_sum, ny_sum)
        if nx == 0. and ny == 0.:
            return

        # Diminishing returns cap on multi-blocker stacks.
        max_single = max(push_force_n(a) * lev for a, _, _, _, lev in contenders)
        f_blk = min(f_blk_raw, max_single * DOUBLE_TEAM_CAP)

        # Defender's drive intent along +n (toward protected point).
        tx, ty = unit(target.target[0] - target.x, target.target[1] - target.y)
        inward_intent = tx * nx + ty * ny
        if inward_intent <= -0.25:
            # Defender is actively retreating away from the protected point: never pull him back.
            return
        f_def = push_force_n(target) * max(.35, max(0., inward_intent))
        total_f = f_blk + f_def
        ratio = f_blk / total_f if total_f > 1e-9 else .5

        # Decompose defender's current velocity into normal (toward protected point) & tangent.
        v_in = target.vx * nx + target.vy * ny
        rx, ry = -ny, nx
        v_tan = target.vx * rx + target.vy * ry
        blk_v_tan = lead_actor.vx * rx + lead_actor.vy * ry
        rel_tan = v_tan - blk_v_tan

        # Lateral shed check: agile defender working around blocker's shoulder.
        shed_cap = defender_shed_speed_mps(target)
        mirror_cap = mirror_speed_mps(lead_actor) * (1.25 if len(contenders) > 1 else 1.)
        tan_intent = abs(tx * rx + ty * ry)
        lateral_drive = max(abs(rel_tan), tan_intent * shed_cap)
        excess_lat = max(0., lateral_drive - mirror_cap)
        clearance_m = (lead_actor.radius + target.radius) * SHED_CLEARANCE_FRAC

        key = (lead_actor.id, target.id)
        eng = self.sustained.get(key)
        if eng is not None and excess_lat > 0.:
            eng['shed_m'] += excess_lat * dt
            if eng['shed_m'] >= clearance_m:
                eng['outcome'] = 'shed'
                self.shed_cooldown[key] = s.now + 350
                sign_tan = 1. if (rel_tan if abs(rel_tan) > .2 else (tx * rx + ty * ry)) >= 0. else -1.
                target.vx += rx * sign_tan * SHED_BURST_MPS
                target.vy += ry * sign_tan * SHED_BURST_MPS
                return

        # Normal pushing resolution: stalemate, drive-back, or defender bull-rush.
        if ratio > STALEMATE_HIGH_RATIO:
            # Blocker wins the leverage push -> drive defender backward along -n.
            net_f = f_blk - f_def
            a_drive = min(lead_actor.a.acceleration * 1.15, net_f / max(1., target.a.mass))
            # Cancel inward closing first, then accelerate backward along -n.
            damp = exp(-STALEMATE_DAMP_PER_S * dt)
            new_v_in = (v_in * damp if v_in > 0. else v_in) - a_drive * dt
            # Cap backward speed to blocker's forward drive speed.
            max_back = min(lead_actor.a.maximum_speed * .45, 7.5)
            new_v_in = max(-max_back, new_v_in)
            dv_n = new_v_in - v_in
            target.vx += dv_n * nx
            target.vy += dv_n * ny
            if eng is not None:
                eng['drive_m'] += max(0., -new_v_in) * dt
                eng['outcome'] = 'drive_back'
                if not eng['drove_back'] and eng['drive_m'] >= DRIVE_BACK_EVENT_M:
                    eng['drove_back'] = True
                    self.engine.emit('block_drive_back', 'RB-3.44', blocker=lead_actor.id,
                                     target=target.id, drive_back_m=round(eng['drive_m'], 3))
            # Physics balance load if shove acceleration is overwhelming.
            if a_drive > BALANCE_SHOVE_ACCEL and hasattr(self.match, 'c3_add'):
                load = (a_drive - BALANCE_SHOVE_ACCEL) * BALANCE_SHOVE_RATE * dt
                self.match.c3_add(target, ('block_shove', lead_actor.id), load, True, s.now)
        elif ratio >= STALEMATE_LOW_RATIO:
            # Equal-strength stalemate: neutralize inward surge, mirror lateral speed.
            if v_in > 0.:
                damp = exp(-STALEMATE_DAMP_PER_S * dt)
                dv_n = v_in * (damp - 1.)
                target.vx += dv_n * nx
                target.vy += dv_n * ny
            if eng is not None and eng['outcome'] == 'stalemate':
                eng['outcome'] = 'stalemate'
        else:
            # Defender is stronger: partial absorption only, blocker gets pushed back.
            absorbed = (v_in if v_in > 0. else 0.) * (1. - exp(-STALEMATE_DAMP_PER_S * ratio * dt))
            target.vx -= absorbed * nx
            target.vy -= absorbed * ny
            push_a = min(target.a.acceleration, (f_def - f_blk) / max(1., lead_actor.a.mass))
            lead_actor.vx += push_a * dt * nx
            lead_actor.vy += push_a * dt * ny
            if eng is not None:
                eng['outcome'] = 'overpowered'

        # Dampen excess tangential slip within blocker's mirroring capacity (body wall, no grip).
        if abs(rel_tan) > 1e-6 and mirror_cap > 0.:
            bleed = min(abs(rel_tan), mirror_cap * dt * 3.5)
            sign = 1. if rel_tan > 0. else -1.
            target.vx -= rx * sign * bleed
            target.vy -= ry * sign * bleed

    def drive_with_blocks(self, target, dt, live, carrier):
        before = target.vx, target.vy
        self.drive(target, dt, live, carrier)
        if not live or self.state.ball.carrier == target.id:
            return
        if sustained_enabled(self.port.config):
            self._drive_sustained(target, dt, live, carrier)
            return
        dvx, dvy = target.vx - before[0], target.vy - before[1]
        strongest = 0.
        correction = (0., 0.)
        for actor_id, request in sorted(self.blocks.items()):
            if request[0].target != target.id:
                continue
            active = self.current(actor_id, request)
            if active is None:
                continue
            actor, _, intent = active
            nx, ny, leverage = self.relationship(actor, target, intent.aim)
            if (target.target[0] - target.x) * nx + (target.target[1] - target.y) * ny <= 0:
                continue  # Let an athlete brake or voluntarily turn away.
            absorbed = (dvx * nx + dvy * ny) * block_impedance(actor, target, leverage)
            if absorbed > strongest:
                strongest = absorbed
                correction = absorbed * nx, absorbed * ny
        target.vx -= correction[0]
        target.vy -= correction[1]
