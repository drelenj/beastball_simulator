"""RB-3.45 contact-decision layer (switch `contact_layer`, default OFF).

Pure belief-only option builders surfaced through prism_core.Menu.choose so
decision ratings govern decision QUALITY (error width 0.75 * (1 - r)), never
tendency. Universal across all field athletes; zero position constants.

Covers:
  B1. Carrier contact response: DODGE, RUN_THROUGH, BRACE (owner: 'evasion')
  B2. Defender carrier contact: CONTAIN, DRIVE, HIT_STICK (owner: 'takedown')
  B3. Defender vs blocker: SHED (rip/swim/spin), FIGHT_THROUGH, DISENGAGE (owner: 'defending')
  B4. Off-ball hand-to-hand: PUSH, STAB, HIP_JOCKEY, AVOID (owner: playmaking / defending / pursuit)
"""
from dataclasses import replace
from math import exp, hypot

from . import cognition as C

# B1 Carrier contact constants
CONTACT_HORIZON_S = .42           # Imminent threat time-to-contact window for carrier response
DODGE_MIN_ETA_S = .15             # Minimum time to plant and cut laterally
DODGE_LATERAL_M = 2.8             # Lateral step offset for dodge aim (preserves upfield drive)
BRACE_LOAD_THRESH = .55           # Balance load above which bracing beats fighting grip
DEFAULT_MASS_KG = 226.0
DEFAULT_HEIGHT_M = 2.39

# B2 Defender carrier-contact constants
ENGAGE_RANGE_M = 4.2              # Closing range at which defender picks contain / drive / hit_stick
HELP_NEAR_M = 4.5                 # Teammate within this range favours CONTAIN
SIDELINE_PIN_M = 6.0              # Sideline proximity that favours CONTAIN
HIT_STICK_MIN_CLOSING_MPS = 4.0   # Closing speed threshold where high-impact hit-stick shines

# B3 Defender vs blocker constants
BLOCK_CONTEST_M = 2.6             # Distance to an intervening blocker triggering shed menu
SHED_OFFSET_M = 2.2               # Tangent aim offset around blocker's open shoulder

# B4 Off-ball hand-to-hand constants
OFFBALL_CONTACT_M = 1.65          # Legal upper-body reach window for off-ball push/stab/avoid
OFFBALL_CONTEST_M = 1.85          # Reach window when contesting a loose/in-air ball
OFFBALL_BALL_CONTEST_M = 5.0      # Must be within this distance of ball to hip-jockey for it
OFFBALL_OBSTRUCT_ALIGN = .35      # Opponent must actually obstruct the player's aim path
OFFBALL_SEPARATE_M = 2.4          # Step-off target distance for avoid


def enabled(view):
    return bool('contact_layer' in getattr(view, 'paired_fixes', ())
                or getattr(view, 'contact_layer', False))


def _clamp(v, lo=1., hi=99.):
    return lo if v < lo else hi if v > hi else v


def _unit(dx, dy):
    d = hypot(dx, dy)
    return (dx / d, dy / d) if d > 1e-9 else (0., 0.)


def _est_mass(view, track):
    h = dict(getattr(view, 'body_height', ()) or ()).get(track.entity, DEFAULT_HEIGHT_M)
    return DEFAULT_MASS_KG * (h / DEFAULT_HEIGHT_M) ** 3


def _skill(view, name, default=.70):
    return dict(getattr(view, 'own_skills', ()) or ()).get(name, default)


# ------------------------------------------------------------------ B1 Carrier
def _power_ratio(view, primary, closing):
    strength = _skill(view, 'strength')
    own_mass = view.own_mass_kg or DEFAULT_MASS_KG
    own_speed = hypot(view.body.vx, view.body.vy)
    threat_mass = _est_mass(view, primary)
    return (own_mass * (.5 + .5 * strength) * (1. + .04 * own_speed)) / max(
        1., threat_mass * .85 * (1. + .03 * max(0., closing)))


def _dodge_power(agility, eta, imminent_n):
    space = 1.0 if eta >= DODGE_MIN_ETA_S else .2
    return .75 * space * (.5 + .7 * agility) - .35 * max(0, imminent_n - 1)


def _run_power(ratio, balance, load):
    return .85 * (ratio - .85) + .35 * balance - .8 * load


def carrier_survival(view, opponent, mode, tackle_rate, defenders=()):
    """Convert the existing matchup quantities to odds relative to league contact."""
    baseline = 1. - tackle_rate
    if opponent is None or view.body is None or not enabled(view) or mode not in ('dodge', 'run_through', 'brace'):
        return baseline

    def timing(other):
        dx, dy = other.x - view.x, other.y - view.y
        distance = hypot(dx, dy)
        closing = -((other.vx - view.body.vx) * dx + (other.vy - view.body.vy) * dy) / max(1e-6, distance)
        gap = max(0., distance - 1.2)
        eta = 0. if gap == 0. else gap / closing if closing > .5 else 99.
        return distance, closing, eta

    _, closing, eta = timing(opponent)
    ratio = _power_ratio(view, opponent, closing)
    balance = _skill(view, 'balance')
    load = view.own_balance_load
    if mode == 'run_through':
        if view.own_held:
            edge = .6 * (_skill(view, 'strength') - .70) + .4 * (balance - .70) - 1.4 * load
        else:
            edge = _run_power(ratio, balance - .70, load)
    elif mode == 'dodge':
        nearby = 0
        for rival in defenders:
            distance, _, rival_eta = timing(rival)
            nearby += rival_eta <= .28 or distance <= 2.
        edge = _dodge_power(_skill(view, 'agility'), eta, nearby) - _dodge_power(.70, DODGE_MIN_ETA_S, 1)
    else:
        # The brace offer's urgency grows when overmatched. Urgency is not
        # protection: retaining control still depends on balance and handling.
        edge = (.35 * (_skill(view, 'ball_handling') - .70)
                + .35 * (balance - .70) - .8 * load - .45 * max(0., 1. - ratio))
    odds = baseline * exp(max(-20., min(20., edge)))
    return odds / (tackle_rate + odds) if odds else 0.


def carrier_contact_options(view, belief, tracks, base, base_carry_value=None):
    """Return [Option] for DODGE / RUN_THROUGH / BRACE when carrier is threatened.

    Owned by 'evasion' (quality-scaled via prism_core.Menu). Values live on the
    exact same scale as the carrier's current carry option so they compete
    cleanly without creating a tendency toward or away from passing/shooting.
    """
    from .prism_core import Option, proposed

    if not enabled(view) or not view.holds_ball or view.role != 'field' or view.body is None:
        return []
    vx, vy = view.body.vx, view.body.vy
    strength = _skill(view, 'strength')
    agility = _skill(view, 'agility')
    balance = _skill(view, 'balance')
    handling = _skill(view, 'ball_handling')
    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light == 'red'}

    threats = []
    for o in tracks:
        if o.team in (view.team, 'ball') or o.role != 'field' or o.entity in protected:
            continue
        dx, dy = o.x - view.x, o.y - view.y
        d = hypot(dx, dy)
        closing = -((o.vx - vx) * dx + (o.vy - vy) * dy) / d if d > 1e-6 else 0.
        gap = max(0., d - 1.2)
        eta = 0. if gap <= 0. else gap / closing if closing > .5 else 99.
        if eta <= CONTACT_HORIZON_S or d <= 2.1:
            threats.append((round(eta, 3), d, closing, o))
    threats.sort(key=lambda r: (r[0], r[1], r[3].entity))
    if not threats and not view.own_held:
        return []

    anchor = base_carry_value if base_carry_value is not None else 2.0
    load = getattr(view, 'own_balance_load', 0.)
    options = []

    if view.own_held:
        # Held in a wrap: fight through grip while balance holds, else brace to prevent strip.
        raw_fight = .70 + .6 * strength + .4 * balance - 1.4 * load
        raw_brace = .35 + 1.15 * max(0., load - .20) + .35 * (1. - handling)
        shift = (anchor + .05) - max(raw_fight, raw_brace)
        fwd = (_clamp(view.x + view.attack_sign * 4., 4., 96.), _clamp(view.y, 6., 94.))
        options.append(Option(replace(proposed(base, 'carry', aim=fwd), contact='run_through', technique='run_through'),
                              round(raw_fight + shift, 6), 'evasion', 'contact:run_through'))
        options.append(Option(replace(proposed(base, 'carry', aim=(round(view.x, 3), round(view.y, 3))),
                                      contact='brace', technique='brace'),
                              round(raw_brace + shift, 6), 'evasion', 'contact:brace'))
        return options

    eta, dist, closing, primary = threats[0]
    imminent_n = sum(1 for t in threats if t[0] <= .28 or t[1] <= 2.0)

    # Ensure dodge and run-through drive upfield rather than drifting behind the line.
    ax, ay = (base.aim[0] - view.x, base.aim[1] - view.y) if base.aim else (float(view.attack_sign), 0.)
    if ax * view.attack_sign < .35 * hypot(ax, ay):
        ax, ay = float(view.attack_sign), 0.
    ux, uy = _unit(ax, ay)
    if ux == 0. and uy == 0.:
        ux, uy = float(view.attack_sign), 0.
    dx, dy = primary.x - view.x, primary.y - view.y
    side = 1. if (-uy) * dx + ux * dy < 0. else -1.

    # 1. DODGE: step away from primary threat's closing line while staying inboard of sidelines
    cand_y = view.y + uy * 3.8 + ux * side * DODGE_LATERAL_M
    if cand_y < 7.0 or cand_y > 93.0:
        side = -side
    dodge_aim = (round(_clamp(view.x + ux * 3.8 - uy * side * DODGE_LATERAL_M, 4., 96.), 3),
                 round(_clamp(view.y + uy * 3.8 + ux * side * DODGE_LATERAL_M, 6., 94.), 3))
    raw_dodge = _dodge_power(agility, eta, imminent_n)

    # 2. RUN_THROUGH: lower shoulder; wins on mass, momentum, Strength & Balance advantage
    power_ratio = _power_ratio(view, primary, closing)
    run_aim = (round(_clamp(view.x + ux * 6.0, 4., 96.), 3), round(_clamp(view.y + uy * 6.0, 6., 94.), 3))
    raw_run = _run_power(power_ratio, balance, load)

    # 3. BRACE: protect ball and absorb hit; best when outnumbered, outmatched, or off-balance
    raw_brace = .20 + .55 * max(0, imminent_n - 1) + .80 * max(0., load - .2) + .45 * max(0., 1.0 - power_ratio)

    # D3: anchor best contact response at plain carry_anchor (zero inflation) so contact style never suppresses passes.
    shift = anchor - max(raw_dodge, raw_run, raw_brace)
    options.append(Option(replace(proposed(base, 'carry', aim=dodge_aim), contact='dodge', technique='juke'),
                          round(raw_dodge + shift, 6), 'evasion', 'contact:dodge'))
    options.append(Option(replace(proposed(base, 'carry', aim=run_aim), contact='run_through', technique='run_through'),
                          round(raw_run + shift, 6), 'evasion', 'contact:run_through'))
    options.append(Option(replace(proposed(base, 'carry', aim=(round(view.x, 3), round(view.y, 3))),
                                  contact='brace', technique='brace'),
                          round(raw_brace + shift, 6), 'evasion', 'contact:brace'))
    return options


# ------------------------------------------------------------------ D1(a) Carrier vs Visible Archer Draw
def archer_draw_response_options(view, belief, tracks, base, base_carry_value=None):
    """Return [Option] for cut / handoff / pass when an opposing Archer is visibly at full draw.

    Strictly belief-driven and economically valued:
      value(archer_cut) = anchor + expected_freeze_loss_avoided - (tackle_cost + progress_cost)
    No flat bonus over carry and no agility tendency bonus in Option.value
    (agility only sharpens cut execution geometry).
    """
    from .prism_core import Option, proposed
    from . import cognition_rb3 as RB, paired_policy as paired
    from .ladder import pass_target
    from .throw_speed import release_speed

    if not enabled(view) or not view.holds_ball or view.role != 'field' or view.body is None:
        return []
    windups = getattr(view, 'visible_windups', ()) or ()
    if not any('archer' in w for w in windups):
        return []

    anchor = base_carry_value if base_carry_value is not None else 2.0
    agility = _skill(view, 'agility')
    sign = view.attack_sign
    # Public field geometry: opposing Archer platform sits 5 m past opponent endline at y=50.
    archer_x, archer_y = (105.0 if sign > 0 else -5.0), 50.0
    archer_dist = hypot(view.x - archer_x, view.y - archer_y)
    ax, ay = _unit(view.x - archer_x, view.y - archer_y)
    if ax == 0. and ay == 0.:
        ax, ay = -float(sign), 0.
    # Perpendicular vector to line of fire; jink against current lateral velocity to break Archer lead.
    px, py = -ay, ax
    lat_v = view.body.vx * px + view.body.vy * py
    if lat_v > 1.0:
        side = -1.
    elif lat_v < -1.0:
        side = 1.
    else:
        side = 1. if (50.0 - view.y) * py >= 0. else -1.
    # Keep lateral cut strictly inboard of sidelines (boundary safety).
    cut_lat = 3.5 + 1.5 * agility  # Agility sharpens execution geometry only, never menu value.
    if view.y + py * side * cut_lat < 9.0 or view.y + py * side * cut_lat > 91.0:
        side = -side
    cut_aim = (round(_clamp(view.x + sign * 2.5 + px * side * cut_lat, 5., 95.), 3),
               round(_clamp(view.y + py * side * cut_lat, 8., 92.), 3))

    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light in ('red', 'amber')}
    opps = [t for t in tracks if t.team not in (view.team, 'ball') and t.role == 'field']
    active_opps = [o for o in opps if o.entity not in protected]
    mates = sorted(
        (t for t in tracks if t.team == view.team and t.role == 'field'
         and t.entity != view.athlete and t.entity not in protected
         and not C.in_own_zone(t.team, t.x, t.y, view)),
        key=lambda t: (hypot(t.x - view.x, t.y - view.y), t.entity),
    )

    # Expected freeze loss avoided: higher when closer to Archer; lower if already moving rapidly laterally.
    hit_prob = max(.30, min(.90, 1.0 - (archer_dist - 15.0) / 80.0))
    lateral_discount = max(.55, 1.0 - max(0., abs(lat_v) - 3.0) * .10)
    freeze_gain = .78 * hit_prob * lateral_discount

    # Tackle cost of stepping laterally: only defenders within immediate reach or actively closing (not stalled/blocked).
    tackle_cost = 0.0
    vx, vy = view.body.vx, view.body.vy
    for o in active_opps:
        dx, dy = o.x - view.x, o.y - view.y
        d = hypot(dx, dy)
        if d > 7.0:
            continue
        closing = -((o.vx - vx) * dx + (o.vy - vy) * dy) / max(1e-6, d)
        eta = max(0., d - 1.2) / closing if closing > .5 else 99.
        if d <= 2.6:
            tackle_cost += .55
        elif closing > 1.0 and (eta <= .65 or (d <= 4.2 and closing > 1.5)):
            tackle_cost += .42
        elif closing > 1.0 and eta <= 1.05:
            tackle_cost += .20
    if view.own_held:
        tackle_cost += .65

    # Progress cost of giving up straight upfield drive for a lateral step.
    progress_cost = .20

    # Check whether a safe escort is within handoff reach (breaks target lock without slowing down).
    escort = None
    escort_sep = 0.0
    for mate in mates:
        d = hypot(mate.x - view.x, mate.y - view.y)
        if d <= 2.6:
            m_sep = min((hypot(o.x - mate.x, o.y - mate.y) for o in active_opps), default=10.0)
            if m_sep >= 2.2:
                escort = (mate, d, m_sep)
                escort_sep = m_sep
                break

    cut_val = anchor + freeze_gain - tackle_cost - progress_cost - (.12 if escort is not None else 0.)
    options = [
        Option(replace(proposed(base, 'carry', aim=cut_aim), contact='dodge', technique='juke'),
               round(cut_val, 6), 'evasion', 'contact:archer_cut'),
    ]

    # Safe handoff to an open escorting teammate: valued strictly by freeze_gain minus handoff exchange cost.
    if escort is not None:
        mate, d, m_sep = escort
        handoff_cost = .24 + .10 * (d / 2.6) + max(0., 3.5 - m_sep) * .12
        ho_val = anchor + freeze_gain - handoff_cost
        options.append(Option(proposed(base, 'handoff', mate.entity, (round(mate.x, 3), round(mate.y, 3))),
                              round(ho_val, 6), 'playmaking', f'contact:archer_handoff:{mate.entity}'))

    # Safe led pass ONLY to a clearly open teammate with wide lane clearance.
    release_s = RB.release_time_s(view)
    pressured = RB.is_pressured(view, opps)
    threats = paired.opponents(view, tracks) if paired.enabled(view, 'arrival_lane') else opps
    best_pass = None
    best_p_val = -1e9
    for mate in mates:
        d = hypot(mate.x - view.x, mate.y - view.y)
        if not (RB.PASS_MIN_M <= d <= 20.0):
            continue
        sep = min((hypot(o.x - mate.x, o.y - mate.y) for o in opps), default=10.0)
        if sep < 2.8:
            continue
        pv = RB.pass_value(view, mate, opps, pressured, belief.max_track_age_ms if belief else 2000)
        if pv is None:
            continue
        val, gain, _ = pv
        speed = (pass_target(view, mate.entity, d) if paired.enabled(view, 'pass_speed')
                 else release_speed(d, view.max_throw_speed if paired.enabled(view, 'arrival_lane') else 120.))
        speed = min(speed, max(24.0, min(38.0, d * 2.4)))
        lead_s = release_s + d / max(12.0, speed)
        led_aim = (round(max(5.0, min(95.0, mate.x + mate.vx * lead_s)), 3),
                   round(max(8.0, min(92.0, mate.y + mate.vy * lead_s)), 3))
        if min(led_aim[0], 100. - led_aim[0], led_aim[1], 100. - led_aim[1]) < 7.0:
            continue
        margin = (paired.arrival_clearance(view, led_aim, speed, 1.5, threats)
                  if paired.enabled(view, 'arrival_lane') else RB.lane_margin(view, mate, opps, speed))
        if margin < 1.2:
            continue
        # Value the pass by its natural pass_value plus expected freeze loss avoided (never a flat spam bonus).
        p_val = val + freeze_gain
        if p_val > best_p_val:
            best_p_val = p_val
            best_pass = Option(proposed(base, 'pass', mate.entity, led_aim, speed=round(speed, 3),
                                        height=1.5, technique='quick_led'),
                               round(p_val, 6), 'playmaking', f'contact:archer_pass:{mate.entity}')
    if best_pass is not None:
        options.append(best_pass)
    return options


# ------------------------------------------------------------------ B2 Defender vs Carrier
def defender_carrier_contact_options(view, tracks, base, target, base_value):
    """Return [Option] for CONTAIN / DRIVE / HIT_STICK against believed carrier.

    Owned by 'takedown' (quality-scaled via prism_core.Menu).
    """
    from .prism_core import Option, proposed

    if not enabled(view) or target is None or view.body is None:
        return []
    dist = hypot(target.x - view.x, target.y - view.y)
    if dist > ENGAGE_RANGE_M and view.own_hold_target != target.entity:
        return []

    own_mass = view.own_mass_kg or DEFAULT_MASS_KG
    carrier_mass = _est_mass(view, target)
    strength = _skill(view, 'strength')
    tackling = _skill(view, 'tackling')
    balance = _skill(view, 'balance')
    load = getattr(view, 'own_balance_load', 0.)

    dx, dy = target.x - view.x, target.y - view.y
    ux, uy = _unit(dx, dy)
    closing = (view.body.vx - target.vx) * ux + (view.body.vy - target.vy) * uy

    mates_near = sum(
        1 for t in tracks if t.team == view.team and t.role == 'field'
        and t.entity != view.athlete and hypot(t.x - target.x, t.y - target.y) <= HELP_NEAR_M
    )
    near_sideline = min(target.y, 100. - target.y) <= SIDELINE_PIN_M
    size_adv = (own_mass * (.5 + .5 * strength)) / max(1., carrier_mass * .85)
    aim = (round(target.x, 3), round(target.y, 3))

    # 1. CONTAIN (wrap & hold up): shines with close help, sideline pin, or stronger carrier
    contain_val = (base_value + .20
                   + .25 * min(2, mates_near)
                   + (.30 if near_sideline else 0.)
                   + .55 * max(0., 1.0 - size_adv)
                   + .35 * load)
    opt_contain = Option(replace(proposed(base, 'press', target.entity, aim),
                                 contact='wrap', technique='contain'),
                         round(contain_val, 6), 'takedown', 'contact:contain')

    # 2. DRIVE (drive down now): shines with size/strength/tackling leverage or isolated carrier
    drive_val = (base_value + .32
                 + .60 * (size_adv - .85)
                 + .35 * tackling
                 + (.25 if mates_near == 0 else 0.)
                 - .50 * load)
    opt_drive = Option(replace(proposed(base, 'tackle', target.entity, aim),
                               contact='takedown', technique='drive'),
                       round(drive_val, 6), 'takedown', 'contact:drive')

    # 3. HIT_STICK (no grip, high-impulse knock-down): shines at high closing speed & mass/balance
    hit_speed_factor = max(-.5, (closing - HIT_STICK_MIN_CLOSING_MPS) / 4.5)
    hit_val = (base_value + .28
               + .85 * hit_speed_factor
               + .50 * (size_adv - .90)
               + .25 * balance
               - (.80 if view.own_hold_target == target.entity else 0.))
    opt_hit = Option(replace(proposed(base, 'tackle', target.entity, aim),
                             contact='hit_stick', technique='hit_stick'),
                     round(hit_val, 6), 'takedown', 'contact:hit_stick')

    return [opt_contain, opt_drive, opt_hit]


# ------------------------------------------------------------------ B3 Defender vs Blocker
def defender_block_shed_options(view, tracks, base, carrier_track, base_value):
    """Return [Option] for SHED (rip/swim/spin), FIGHT_THROUGH, DISENGAGE vs an intervening blocker.

    Valued by estimated time saved to reach the carrier; owned by 'defending'.
    """
    from .prism_core import Option, proposed

    if not enabled(view) or carrier_track is None or view.body is None:
        return []
    cx, cy = carrier_track.x, carrier_track.y
    cdx, cdy = cx - view.x, cy - view.y
    cdist = hypot(cdx, cdy)
    if cdist < 1.5:
        return []
    cux, cuy = cdx / cdist, cdy / cdist
    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light == 'red'}

    # Find opposing non-carrier field players between defender and carrier within BLOCK_CONTEST_M.
    blockers = []
    for t in tracks:
        if (t.team in (view.team, 'ball') or t.role != 'field'
                or t.entity == carrier_track.entity or t.entity in protected):
            continue
        d = hypot(t.x - view.x, t.y - view.y)
        if d > BLOCK_CONTEST_M:
            continue
        align = ((t.x - view.x) * cux + (t.y - view.y) * cuy) / max(1e-6, d)
        if align >= .35:
            blockers.append((d, t))
    if not blockers:
        return []
    blockers.sort(key=lambda r: (r[0], r[1].entity))
    blk = blockers[0][1]
    double_teamed = len(blockers) >= 2

    own_mass = view.own_mass_kg or DEFAULT_MASS_KG
    blk_mass = _est_mass(view, blk)
    strength = _skill(view, 'strength')
    agility = _skill(view, 'agility')
    blocking = _skill(view, 'blocking')
    own_speed = hypot(view.body.vx, view.body.vy)
    power_adv = (own_mass * (.5 + .5 * strength) * (.5 + .5 * blocking)) / max(1., blk_mass * .75)

    # Tangent vector perpendicular to (defender -> blocker) choosing the side closer to carrier.
    bux, buy = _unit(blk.x - view.x, blk.y - view.y)
    rx, ry = -buy, bux
    side = 1. if (cx - blk.x) * rx + (cy - blk.y) * ry >= 0. else -1.
    shed_aim = (round(_clamp(blk.x + rx * side * SHED_OFFSET_M + bux * 1.2), 3),
                round(_clamp(blk.y + ry * side * SHED_OFFSET_M + buy * 1.2, 2., 98.), 3))

    dt_pen = .45 if double_teamed else 0.
    rip_val = base_value + .36 + .60 * (power_adv - .85) + .40 * (blocking - .50) - dt_pen
    swim_val = base_value + .38 + .85 * (agility - .50) - dt_pen
    spin_val = base_value + .36 + .65 * (agility - .50) + .22 * min(1., own_speed / 6.0) - dt_pen
    fight_val = base_value + .44 + .90 * (power_adv - .90) - (.75 if double_teamed else 0.)
    disengage_aim = (round(_clamp(view.x + rx * side * 3.8 - bux * 1.0), 3),
                     round(_clamp(view.y + ry * side * 3.8 - buy * 1.0, 2., 98.), 3))
    disengage_val = base_value + .15 + (.65 if double_teamed else 0.) + .45 * max(0., 1.0 - max(power_adv, agility + .2))

    return [
        Option(replace(proposed(base, 'press', carrier_track.entity, shed_aim),
                       contact='shed', technique='rip'),
               round(rip_val, 6), 'defending', 'contact:shed:rip'),
        Option(replace(proposed(base, 'press', carrier_track.entity, shed_aim),
                       contact='shed', technique='swim'),
               round(swim_val, 6), 'defending', 'contact:shed:swim'),
        Option(replace(proposed(base, 'press', carrier_track.entity, shed_aim),
                       contact='shed', technique='spin'),
               round(spin_val, 6), 'defending', 'contact:shed:spin'),
        Option(replace(proposed(base, 'press', carrier_track.entity, (round(cx, 3), round(cy, 3))),
                       contact='bull_rush', technique='bull_rush'),
               round(fight_val, 6), 'defending', 'contact:fight_through'),
        Option(replace(proposed(base, 'position', None, disengage_aim),
                       contact='disengage', technique='disengage'),
               round(disengage_val, 6), 'defending', 'contact:disengage'),
    ]


# ------------------------------------------------------------------ B4 Off-Ball Hand-to-Hand
def offball_hand_options(view, belief, tracks, base, *, owner, base_value=1.0, contest=False,
                         has_block_option=False):
    """Return [Option] for PUSH / STAB / HIP_JOCKEY / AVOID between two opposing off-ball players.

    Strictly legal upper-body / hip-jockeying only (never gripping/pulling;
    skips protected Keepers and frozen players). Only surfaces when an opponent
    actually obstructs the player's aim path or contests a nearby loose/in-air
    ball, and never replaces an assigned blocking engagement.
    """
    from .prism_core import Option, proposed

    if not enabled(view) or view.holds_ball or view.role != 'field' or view.body is None:
        return []
    if has_block_option and not contest:
        return []
    if contest:
        course = getattr(belief, 'ball_course', None)
        if course is not None and hypot(course.x - view.x, course.y - view.y) > OFFBALL_BALL_CONTEST_M:
            return []

    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light == 'red'}
    reach_m = OFFBALL_CONTEST_M if contest else OFFBALL_CONTACT_M
    opps = [t for t in tracks if t.team not in (view.team, 'ball') and t.role == 'field'
            and t.entity not in protected and not C.in_own_zone(t.team, t.x, t.y, view)]
    nearest = min(opps, key=lambda t: (hypot(t.x - view.x, t.y - view.y), t.entity), default=None)
    if nearest is None or hypot(nearest.x - view.x, nearest.y - view.y) > reach_m:
        return []

    ux, uy = _unit(nearest.x - view.x, nearest.y - view.y)
    goal_aim = base.aim if base.aim is not None else (view.x + view.attack_sign * 4., view.y)
    if not contest:
        ax, ay = _unit(goal_aim[0] - view.x, goal_aim[1] - view.y)
        if ax * ux + ay * uy < OFFBALL_OBSTRUCT_ALIGN:
            return []

    own_mass = view.own_mass_kg or DEFAULT_MASS_KG
    opp_mass = _est_mass(view, nearest)
    strength = _skill(view, 'strength')
    blocking = _skill(view, 'blocking')
    agility = _skill(view, 'agility')
    balance = _skill(view, 'balance')
    size_adv = (own_mass * (.5 + .5 * strength)) / max(1., opp_mass * .85)

    rx, ry = -uy, ux
    away_aim = (round(_clamp(view.x + rx * OFFBALL_SEPARATE_M), 3),
                round(_clamp(view.y + ry * OFFBALL_SEPARATE_M, 2., 98.), 3))

    push_val = base_value - .05 + .50 * (size_adv - .92) + .20 * (blocking - .50)
    stab_val = base_value - .06 + .45 * (agility - .60) + .18 * (blocking - .50)
    avoid_val = base_value + .02 + .45 * max(0., 1.0 - size_adv) + .25 * (agility - .55)

    options = [
        Option(replace(proposed(base, 'position', nearest.entity, goal_aim),
                       contact='offball_push', technique='push'),
               round(push_val, 6), owner, 'contact:offball_push'),
        Option(replace(proposed(base, 'position', nearest.entity, goal_aim),
                       contact='offball_stab', technique='stab'),
               round(stab_val, 6), owner, 'contact:offball_stab'),
        Option(proposed(base, 'position', None, away_aim),
               round(avoid_val, 6), owner, 'contact:avoid'),
    ]
    if contest:
        # Loose or in-air ball contest: legal hip jockeying for inside position.
        jockey_val = base_value + .12 + .40 * (balance - .50) + .30 * (size_adv - .88)
        options.append(Option(replace(proposed(base, 'pursue', nearest.entity, goal_aim),
                                      contact='hip_jockey', technique='hip_jockey'),
                              round(jockey_val, 6), owner, 'contact:hip_jockey'))
    return options
