"""RB/3.17 motor execution, RB/3.44 sustained blocking & RB/3.45 contact physics.

Installed only for the enabled RB/3 profile. All RB/3.44 and RB/3.45 physics
changes are gated behind `sustained_block` and `contact_layer` (both default OFF);
when OFF, behaviour and hashes are byte-identical to RB/3.17.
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
SUSTAINED_REACH_SLACK_M = .45     # Arm-extension hand-fighting envelope to initiate
SUSTAINED_HOLD_SLACK_M = .75      # Max separation across C3 bounce while staying engaged
SUSTAINED_MIN_LEVERAGE = .20      # Minimum cos(angle) on protected side to hold leverage
SUSTAINED_FULL_LEVERAGE = .72     # Squared-up blocker (>=~44 deg) delivers full push
SUSTAINED_MAX_MS = 2500           # Ceiling on a single continuous block commitment
STALEMATE_LOW_RATIO = .42         # Symmetric stalemate band [0.42, 0.56] for equal pairs
STALEMATE_HIGH_RATIO = .56
STALEMATE_DAMP_PER_S = 14.0       # Exponential damping of inward velocity in stalemate
DOUBLE_TEAM_CAP = 1.85            # Diminishing returns cap on stacked blockers
DRIVE_BACK_EVENT_M = .50          # Outward displacement threshold for block_drive_back
MIRROR_WINDOW_S = .24             # Lateral mirroring window: turning * window * skill
SHED_CLEARANCE_FRAC = .55         # Half-shoulder lateral clearance / (r_b + r_t) to shed
SHED_BURST_MPS = 3.0              # Clean tangent separation speed on successful shed
SHED_TECHNIQUE_BOOST = {'rip': 1.38, 'swim': 1.52, 'spin': 1.45}
BALANCE_SHOVE_ACCEL = 8.5         # Net drive-back accel (m/s^2) above which balance loads
BALANCE_SHOVE_RATE = .55          # Balance load per second per m/s^2 excess shove

# ------------------------------------------------ RB-3.45 contact-layer physics
OFFBALL_PUSH_RANGE_M = 2.0        # Legal upper-body push / stab / hip-jockey contact range
OFFBALL_COOLDOWN_MS = 850         # Minimum gap between discrete off-ball hand impulses
OFFBALL_PUSH_IMPULSE_S = .09      # Effective hand-contact duration (s) for legal shove
OFFBALL_STAB_IMPULSE_S = .05      # Shorter crisp two-hand stab duration
HIT_STICK_RANGE_M = 2.0           # Body-contact range for no-grip hit-stick shock
HIT_STICK_LOAD_SCALE = .11        # Balance load per m/s closing speed on legal hit-stick


def sustained_enabled(config):
    return bool(getattr(config, 'sustained_block', False)
                or 'sustained_block' in getattr(config, 'rb333', ()))


def contact_layer_enabled(config):
    return bool(getattr(config, 'contact_layer', False)
                or 'contact_layer' in getattr(config, 'rb333', ()))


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
        if 'read_handoff' in port.paired_fixes:
            self.read_gives = {}
            self.read_witness = None
        self.engaged = {}
        self.sustained = {}           # RB-3.44: (blocker_id, target_id) -> engagement physics state
        self.shed_cooldown = {}       # RB-3.44: (blocker_id, target_id) -> until_ms
        self.offball_cooldown = {}    # RB-3.45: (actor_id, target_id) -> until_ms
        self.drive = self.match.c3_desired
        self.match.c3_desired = self.drive_with_blocks
        self.match.native_sustained_block_pair = self.owns_pair
        self.complete_match = self.engine.complete
        self.engine.complete = self.finish

    def owns_pair(self, a_id, b_id):
        """True when sustained_block owns this opposing pair (prevents kernel double-shove)."""
        if not sustained_enabled(self.port.config):
            return False
        return (a_id, b_id) in self.engaged or (b_id, a_id) in self.engaged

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
            delay = handoff_delay_ms(actor.a.ball_handling)
            if 'read_handoff' in p.paired_fixes and intent.technique == 'read_handoff':
                delay = min(delay, max(0, intent.wait_ms))
            release = s.now + delay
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
            witness = {}
            if 'read_handoff' in p.paired_fixes:
                from native.read_handoff import stride

                speed, past = stride(target.vx, target.vy, actor.vx, actor.vy)
                read = self.read_witness if intent.technique == 'read_handoff' else None
                witness = dict(receiver_speed_share=speed/target.a.maximum_speed,
                               receiver_top_speed=target.a.maximum_speed,
                               receiver_forward_mps=target.vx*s.attack_sign(actor.team),
                               relative_past_mps=past, read_choice='give' if read else None,
                               conflict_defender=read['conflict_defender'] if read else None,
                               assignment=read['assignment'] if read else None,
                               scripted=intent.technique == 'jet_handoff' or bool(read and read.get('kind')=='planned'))
                witness['kind'] = ('planned' if witness['scripted'] else
                                   read.get('kind', 'opportunity') if read else 'opportunity')
                p.pending[actor.id]['handoff_kind'] = witness['kind']
            self.engine.emit('handoff_start', 'RB-3.17', giver=actor.id, receiver=target.id,
                             command_id=command.command_id, due_ms=release, **witness)
            if intent.technique == 'read_handoff' and hasattr(p, 'run_by_log'):
                p.run_by_log.exchange_sample(p, actor.id, 'start')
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
        if 'read_handoff' in p.paired_fixes:
            default_kind = 'planned' if command.intent.technique == 'jet_handoff' else 'opportunity'
            data['kind'] = pending.get('handoff_kind') or default_kind
        if self.match.rng['ball'].random() < secure:
            if command.intent.technique == 'read_handoff' and hasattr(p, 'run_by_log'):
                p.run_by_log.exchange_sample(p, giver.id, 'complete')
            saved = vars(ball).copy()
            previous_inside = e.possession.carry_inside
            own_zone = s.own_zone(giver.team)
            zone_entry = (e.zone(ball.x, ball.y) != own_zone and e.zone(receiver.x, receiver.y) == own_zone)
            if zone_entry:
                e.possession.carry_inside = True
            ball.carrier = ball.last_releaser = None
            ball.x, ball.y, ball.z = point
            if not e.acquire(receiver.id):
                if command.intent.technique == 'read_handoff' and hasattr(p, 'run_by_log'):
                    give = p.run_by_log.gives.get(giver.id)
                    if give is not None:
                        give.pop('complete', None)
                vars(ball).clear()
                vars(ball).update(saved)
                e.possession.carry_inside = previous_inside
                p.resolve(giver.id, 'rejected_acquisition')
                return
            self.match.c3_reconcile()
            if data.get('kind')=='planned' and command.intent.technique=='read_handoff':
                data['catch_speed_mps'] = receiver.speed
            e.emit('handoff_complete', 'RB-3.17', **data)
            self.last_handoff[receiver.id] = (giver.id, s.now)
            if 'read_handoff' in p.paired_fixes and command.intent.technique == 'read_handoff':
                self.read_gives[giver.id] = receiver.id, s.now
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
        raw_align = max(0., nx * px + ny * py)
        radius = (blocker.radius + target.radius) * self.match.assume['body_radius_scale']
        gap = hypot(blocker.x - target.x, blocker.y - target.y)
        if sustained_enabled(self.port.config):
            key = (blocker.id, target.id)
            if self.shed_cooldown.get(key, -1) > self.state.now:
                return nx, ny, 0.
            already = key in self.engaged
            slack = SUSTAINED_HOLD_SLACK_M if already else SUSTAINED_REACH_SLACK_M
            between = (blocker.x - point[0]) * px + (blocker.y - point[1]) * py <= radius + slack
            if gap > radius + slack or not between or raw_align < SUSTAINED_MIN_LEVERAGE:
                return nx, ny, 0.
            # A squared-up blocker (align >= ~0.72) delivers full pushing leverage.
            leverage = min(1., raw_align / SUSTAINED_FULL_LEVERAGE)
            return nx, ny, leverage
        separating = (blocker.vx - target.vx) * nx + (blocker.vy - target.vy) * ny
        between = (blocker.x - point[0]) * px + (blocker.y - point[1]) * py <= CONTACT_EPS_M
        leverage = raw_align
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
            # D1(b): release sustained block once carrier is past the block point so blocker can escort/cover.
            car_id = s.ball.carrier
            if car_id and car_id in s.players and s.players[car_id].team == actor.team:
                car = s.players[car_id]
                sign = s.attack_sign(actor.team)
                if sign * (car.x - actor.x) > 4.0 or hypot(car.x - actor.x, car.y - actor.y) > 9.0:
                    return None
            return actor, target, intent
        if (s.period != period or s.now - intent.decided_ms >= self.port.config.decision_ms or
                getattr(actor, 'native_intent', None) is not intent or self.block_reason(actor, target)):
            return None
        return actor, target, intent

    def resolve_contact_layer(self):
        """RB-3.45 legal off-ball hand-to-hand (push/stab/hip_jockey) and no-grip hit-stick."""
        if not contact_layer_enabled(self.port.config):
            return
        s, e, m = self.state, self.engine, self.match
        if s.phase != self.port.types.Phase.LIVE or blanket_hold(e):
            return
        for actor in sorted(s.players.values(), key=lambda p: p.id):
            if not actor.active or actor.role != 'field' or actor.posture != 'upright' or not e.eligible(actor):
                continue
            intent = getattr(actor, 'native_intent', None)
            if intent is None or intent.target is None:
                continue
            contact = getattr(intent, 'contact', None)
            if contact not in ('offball_push', 'offball_stab', 'hip_jockey', 'hit_stick'):
                continue
            target = s.players.get(intent.target)
            if target is None or not target.active or target.team == actor.team or target.posture != 'upright':
                continue
            if target.frozen(s.now):
                continue
            key = (actor.id, target.id)
            if self.offball_cooldown.get(key, -1) > s.now:
                continue
            gap = hypot(target.x - actor.x, target.y - actor.y)
            nx, ny = unit(target.x - actor.x, target.y - actor.y)
            if nx == 0. and ny == 0.:
                continue
            if contact == 'hit_stick':
                if s.ball.carrier != target.id or gap > HIT_STICK_RANGE_M:
                    continue
                if not e.contact_legal(actor, target, 'tackle', reach=False)[0]:
                    continue
                closing = max(0., (actor.vx - target.vx) * nx + (actor.vy - target.vy) * ny)
                if closing < 1.8:
                    continue
                # No grip: pure momentum shock & balance load. Physics decides knockdown.
                mass_ratio = (actor.a.mass * (.5 + .5 * actor.a.strength)) / max(1., target.a.mass * (.5 + .5 * target.a.balance))
                dv = min(6.5, closing * .45 * mass_ratio)
                target.vx += dv * nx
                target.vy += dv * ny
                actor.vx -= dv * .35 * nx
                actor.vy -= dv * .35 * ny
                if hasattr(m, 'c3_add'):
                    load = closing * HIT_STICK_LOAD_SCALE * mass_ratio
                    m.c3_add(target, ('shock', actor.id), load, True, s.now)
                self.offball_cooldown[key] = s.now + OFFBALL_COOLDOWN_MS
                e.emit('hit_stick_contact', 'RB-3.45', actor=actor.id, target=target.id,
                       closing_mps=round(closing, 3), dv_mps=round(dv, 3))
            else:
                # Strictly legal off-ball contact: never on carrier, never on protected Keeper, never grip/pull.
                if s.ball.carrier in (actor.id, target.id) or gap > OFFBALL_PUSH_RANGE_M:
                    continue
                if self.owns_pair(actor.id, target.id):
                    continue  # Sustained block already owns this pair.
                if not e.contact_legal(actor, target, 'block', reach=False)[0]:
                    continue
                f_act = push_force_n(actor)
                f_tgt = push_force_n(target)
                dur = OFFBALL_PUSH_IMPULSE_S if contact == 'offball_push' else OFFBALL_STAB_IMPULSE_S
                if contact == 'hip_jockey':
                    dur = OFFBALL_PUSH_IMPULSE_S * .75
                net = max(0., f_act - .55 * f_tgt)
                dv = min(4.0, (net * dur) / max(1., target.a.mass))
                target.vx += dv * nx
                target.vy += dv * ny
                actor.vx -= dv * .25 * nx
                actor.vy -= dv * .25 * ny
                if dv > 1.8 and hasattr(m, 'c3_add'):
                    m.c3_add(target, ('offball_' + contact, actor.id), (dv - 1.5) * .28, True, s.now)
                self.offball_cooldown[key] = s.now + OFFBALL_COOLDOWN_MS
                e.emit('offball_contact', 'RB-3.45', actor=actor.id, target=target.id,
                       kind=contact, dv_mps=round(dv, 3))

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
                        self.sustained.setdefault(key, dict(
                            shed_m=0., drive_m=0., drove_back=False,
                            origin=(target.x, target.y), normal=(nx, ny), outcome='stalemate'
                        ))
                    e.emit('block_engaged', 'RB-3.17', blocker=actor.id, target=target.id,
                           intent_id=intent.intent_id)
        self.close_engagements(now)
        if not steer:
            self.resolve_contact_layer()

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

        max_single = max(push_force_n(a) * lev for a, _, _, _, lev in contenders)
        f_blk = min(f_blk_raw, max_single * DOUBLE_TEAM_CAP)

        tx, ty = unit(target.target[0] - target.x, target.target[1] - target.y)
        inward_intent = tx * nx + ty * ny
        def_intent = getattr(target, 'native_intent', None)
        def_contact = getattr(def_intent, 'contact', None) if def_intent else None
        def_tech = getattr(def_intent, 'technique', None) if def_intent else None

        if inward_intent <= -0.25 or def_contact == 'disengage':
            # Retreating or disengaging defender: never pull him back.
            return

        bull_boost = 1.12 if def_contact == 'bull_rush' else 1.0
        f_def = push_force_n(target) * bull_boost * max(.50, max(0., inward_intent))
        total_f = f_blk + f_def
        ratio = f_blk / total_f if total_f > 1e-9 else .5

        v_in = target.vx * nx + target.vy * ny
        rx, ry = -ny, nx
        v_tan = target.vx * rx + target.vy * ry
        blk_v_tan = lead_actor.vx * rx + lead_actor.vy * ry
        rel_tan = v_tan - blk_v_tan

        # Lateral shed check: defender executing rip/swim/spin or working laterally around shoulder.
        shed_mult = SHED_TECHNIQUE_BOOST.get(def_tech, 1.0) if def_contact == 'shed' else 1.0
        shed_cap = defender_shed_speed_mps(target) * shed_mult
        mirror_cap = mirror_speed_mps(lead_actor) * (1.25 if len(contenders) > 1 else 1.)
        tan_intent = abs(tx * rx + ty * ry)
        if def_contact == 'shed':
            tan_intent = max(tan_intent, .85)
        lateral_drive = max(abs(rel_tan), tan_intent * shed_cap)
        excess_lat = max(0., lateral_drive - mirror_cap)
        clearance_m = (lead_actor.radius + target.radius) * SHED_CLEARANCE_FRAC

        key = (lead_actor.id, target.id)
        eng = self.sustained.setdefault(key, dict(
            shed_m=0., drive_m=0., drove_back=False,
            origin=(target.x, target.y), normal=(nx, ny), outcome='stalemate'
        ))
        if excess_lat > 0.:
            eng['shed_m'] += excess_lat * dt
            if eng['shed_m'] >= clearance_m:
                eng['outcome'] = 'shed'
                self.shed_cooldown[key] = s.now + 350
                sign_tan = 1. if (rel_tan if abs(rel_tan) > .2 else (tx * rx + ty * ry)) >= 0. else -1.
                target.vx += rx * sign_tan * SHED_BURST_MPS
                target.vy += ry * sign_tan * SHED_BURST_MPS
                if key not in self.engaged:
                    # Defender shed immediately on initial contact before update_blocks registered engagement.
                    self.sustained.pop(key, None)
                    self.engine.emit('block_shed', 'RB-3.17', blocker=lead_actor.id, target=target.id,
                                     duration_ms=max(1, int(round(dt * 1000))), outcome='shed',
                                     drive_back_m=round(eng['drive_m'], 3))
                return

        # Normal pushing resolution: stalemate, drive-back, or overpowered.
        if ratio > STALEMATE_HIGH_RATIO:
            net_f = f_blk - f_def
            a_drive = min(lead_actor.a.acceleration * 1.15, net_f / max(1., target.a.mass))
            damp = exp(-STALEMATE_DAMP_PER_S * dt)
            new_v_in = (v_in * damp if v_in > 0. else v_in) - a_drive * dt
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
            if a_drive > BALANCE_SHOVE_ACCEL and hasattr(self.match, 'c3_add'):
                load = (a_drive - BALANCE_SHOVE_ACCEL) * BALANCE_SHOVE_RATE * dt
                self.match.c3_add(target, ('block_shove', lead_actor.id), load, True, s.now)
        elif ratio >= STALEMATE_LOW_RATIO:
            if v_in > 0.:
                damp = exp(-STALEMATE_DAMP_PER_S * dt)
                dv_n = v_in * (damp - 1.)
                target.vx += dv_n * nx
                target.vy += dv_n * ny
            if eng is not None and eng['outcome'] == 'stalemate':
                eng['outcome'] = 'stalemate'
        else:
            absorbed = (v_in if v_in > 0. else 0.) * (1. - exp(-STALEMATE_DAMP_PER_S * ratio * dt))
            target.vx -= absorbed * nx
            target.vy -= absorbed * ny
            push_a = min(target.a.acceleration, (f_def - f_blk) / max(1., lead_actor.a.mass))
            lead_actor.vx += push_a * dt * nx
            lead_actor.vy += push_a * dt * ny
            if eng is not None:
                eng['outcome'] = 'overpowered'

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
