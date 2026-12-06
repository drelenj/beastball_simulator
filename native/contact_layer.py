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
from math import hypot

from . import cognition as C, cognition_rb3 as RB

# B1 Carrier contact constants
CONTACT_HORIZON_S = .55           # Threat time-to-contact window for carrier response
DODGE_MIN_ETA_S = .16             # Minimum time to plant and cut laterally
DODGE_LATERAL_M = 3.5             # Lateral step offset for dodge aim
BRACE_LOAD_THRESH = .55           # Balance load above which bracing beats fighting grip
DEFAULT_MASS_KG = 226.0
DEFAULT_HEIGHT_M = 2.39

# B2 Defender carrier-contact constants
ENGAGE_RANGE_M = 2.6              # Range at which defender selects contain / drive / hit_stick
HELP_NEAR_M = 7.0                 # Teammate within this range favours CONTAIN
SIDELINE_PIN_M = 8.0              # Sideline proximity that favours CONTAIN
HIT_STICK_MIN_CLOSING_MPS = 5.0   # Closing speed needed for high-impact hit-stick

# B3 Defender vs blocker constants
BLOCK_CONTEST_M = 2.6             # Distance to an intervening blocker triggering shed menu
SHED_OFFSET_M = 2.2               # Tangent aim offset around blocker's open shoulder

# B4 Off-ball hand-to-hand constants
OFFBALL_CONTACT_M = 2.0           # Legal upper-body reach window for off-ball push/stab/jockey
OFFBALL_SEPARATE_M = 2.5          # Step-off target distance for push/avoid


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
    own_speed = hypot(vx, vy)
    own_mass = view.own_mass_kg or DEFAULT_MASS_KG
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
        if eta <= CONTACT_HORIZON_S or d <= 2.4:
            threats.append((round(eta, 3), d, closing, o))
    threats.sort(key=lambda r: (r[0], r[1], r[3].entity))
    if not threats and not view.own_held:
        return []

    anchor = base_carry_value if base_carry_value is not None else 2.0
    load = getattr(view, 'own_balance_load', 0.)
    options = []

    if view.own_held:
        # Held in a wrap: fight through grip while balance holds, else brace to prevent strip.
        fight_val = anchor + (.75 + .6 * strength + .4 * balance - 1.4 * load)
        brace_val = anchor + (.35 + 1.1 * max(0., load - .25) + .35 * (1. - handling))
        fwd = (_clamp(view.x + view.attack_sign * 4.), _clamp(view.y, 3., 97.))
        options.append(Option(replace(proposed(base, 'carry', aim=fwd), contact='run_through', technique='run_through'),
                              round(fight_val, 6), 'evasion', 'contact:run_through'))
        options.append(Option(replace(proposed(base, 'carry', aim=(round(view.x, 3), round(view.y, 3))),
                                      contact='brace', technique='brace'),
                              round(brace_val, 6), 'evasion', 'contact:brace'))
        return options

    eta, dist, closing, primary = threats[0]
    imminent_n = sum(1 for t in threats if t[0] <= .30 or t[1] <= 2.2)
    threat_mass = _est_mass(view, primary)

    # 1. DODGE: step away from primary threat's closing line (strongest with time + Agility)
    ax, ay = (base.aim[0] - view.x, base.aim[1] - view.y) if base.aim else (float(view.attack_sign), 0.)
    ux, uy = _unit(ax, ay)
    if ux == 0. and uy == 0.:
        ux, uy = float(view.attack_sign), 0.
    dx, dy = primary.x - view.x, primary.y - view.y
    side = 1. if (-uy) * dx + ux * dy < 0. else -1.
    dodge_aim = (round(_clamp(view.x + ux * 3.0 - uy * side * DODGE_LATERAL_M), 3),
                 round(_clamp(view.y + uy * 3.0 + ux * side * DODGE_LATERAL_M, 3., 97.), 3))
    dodge_space = 1.0 if eta >= DODGE_MIN_ETA_S else .2
    dodge_val = anchor + (.85 * dodge_space * (.5 + .7 * agility) - .35 * max(0, imminent_n - 1))
    options.append(Option(replace(proposed(base, 'carry', aim=dodge_aim), contact='dodge', technique='juke'),
                          round(dodge_val, 6), 'evasion', 'contact:dodge'))

    # 2. RUN_THROUGH: lower shoulder; wins on mass, momentum, Strength & Balance advantage
    power_ratio = (own_mass * (.5 + .5 * strength) * (1. + .04 * own_speed)) / max(
        1., threat_mass * .85 * (1. + .03 * max(0., closing)))
    run_aim = (round(_clamp(view.x + ux * 6.0), 3), round(_clamp(view.y + uy * 6.0, 3., 97.), 3))
    run_val = anchor + (.90 * (power_ratio - .85) + .35 * balance - .8 * load)
    options.append(Option(replace(proposed(base, 'carry', aim=run_aim), contact='run_through', technique='run_through'),
                          round(run_val, 6), 'evasion', 'contact:run_through'))

    # 3. BRACE: protect ball and absorb hit; best when outnumbered, outmatched, or off-balance
    brace_val = anchor + (.25 + .55 * max(0, imminent_n - 1) + .75 * max(0., load - .2)
                          + .45 * max(0., 1.0 - power_ratio))
    options.append(Option(replace(proposed(base, 'carry', aim=(round(view.x, 3), round(view.y, 3))),
                                  contact='brace', technique='brace'),
                          round(brace_val, 6), 'evasion', 'contact:brace'))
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

    # 1. CONTAIN (wrap & hold up): shines with help nearby, sideline pin, or stronger carrier
    contain_val = (base_value + .25
                   + .45 * min(2, mates_near)
                   + (.40 if near_sideline else 0.)
                   + .50 * max(0., 1.0 - size_adv)
                   + .35 * load)
    opt_contain = Option(replace(proposed(base, 'press', target.entity, aim),
                                 contact='wrap', technique='contain'),
                         round(contain_val, 6), 'takedown', 'contact:contain')

    # 2. DRIVE (drive down now): shines with size/strength/tackling leverage or isolated carrier
    drive_val = (base_value + .30
                 + .65 * (size_adv - .85)
                 + .40 * tackling
                 + (.35 if mates_near == 0 else 0.)
                 - .55 * load)
    opt_drive = Option(replace(proposed(base, 'tackle', target.entity, aim),
                               contact='takedown', technique='drive'),
                       round(drive_val, 6), 'takedown', 'contact:drive')

    # 3. HIT_STICK (no grip, high-impulse knock-down): shines at high closing speed & mass/balance
    hit_speed_factor = max(-.5, (closing - HIT_STICK_MIN_CLOSING_MPS) / 6.0)
    hit_val = (base_value + .10
               + .75 * hit_speed_factor
               + .55 * (size_adv - .90)
               + .25 * balance
               - (.60 if view.own_hold_target == target.entity else 0.))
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
    power_adv = (own_mass * (.5 + .5 * strength) * (.5 + .5 * blocking)) / max(1., blk_mass * .75)

    # Tangent vector perpendicular to (defender -> blocker) choosing the side closer to carrier.
    bux, buy = _unit(blk.x - view.x, blk.y - view.y)
    rx, ry = -buy, bux
    side = 1. if (cx - blk.x) * rx + (cy - blk.y) * ry >= 0. else -1.
    shed_aim = (round(_clamp(blk.x + rx * side * SHED_OFFSET_M + bux * 1.2), 3),
                round(_clamp(blk.y + ry * side * SHED_OFFSET_M + buy * 1.2, 2., 98.), 3))

    # Pick shed technique cleanly from agility / speed profile (rip, swim, spin)
    technique = 'swim' if agility >= .80 else 'spin' if agility >= .68 else 'rip'
    # Value in time-saved units (comparable to defending press options)
    shed_val = base_value + .45 + .85 * (agility - .50) - (.45 if double_teamed else 0.)
    fight_val = base_value + .20 + .95 * (power_adv - .95) - (.75 if double_teamed else 0.)
    disengage_aim = (round(_clamp(view.x + rx * side * 3.8 - bux * 1.0), 3),
                     round(_clamp(view.y + ry * side * 3.8 - buy * 1.0, 2., 98.), 3))
    disengage_val = base_value + .15 + (.65 if double_teamed else 0.) + .45 * max(0., 1.0 - max(power_adv, agility + .2))

    return [
        Option(replace(proposed(base, 'press', carrier_track.entity, shed_aim),
                       contact='shed', technique=technique),
               round(shed_val, 6), 'defending', f'contact:shed:{technique}'),
        Option(replace(proposed(base, 'press', carrier_track.entity, (round(cx, 3), round(cy, 3))),
                       contact='bull_rush', technique='bull_rush'),
               round(fight_val, 6), 'defending', 'contact:fight_through'),
        Option(replace(proposed(base, 'position', None, disengage_aim),
                       contact='disengage', technique='disengage'),
               round(disengage_val, 6), 'defending', 'contact:disengage'),
    ]


# ------------------------------------------------------------------ B4 Off-Ball Hand-to-Hand
def offball_hand_options(view, belief, tracks, base, *, owner, base_value=1.0, contest=False):
    """Return [Option] for PUSH / STAB / HIP_JOCKEY / AVOID between two opposing off-ball players.

    Strictly legal upper-body / hip-jockeying only (never gripping/pulling;
    skips protected Keepers and frozen players).
    """
    from .prism_core import Option, proposed

    if not enabled(view) or view.holds_ball or view.role != 'field' or view.body is None:
        return []
    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light == 'red'}
    opps = [t for t in tracks if t.team not in (view.team, 'ball') and t.role == 'field'
            and t.entity not in protected and not C.in_own_zone(t.team, t.x, t.y, view)]
    nearest = min(opps, key=lambda t: (hypot(t.x - view.x, t.y - view.y), t.entity), default=None)
    if nearest is None or hypot(nearest.x - view.x, nearest.y - view.y) > OFFBALL_CONTACT_M:
        return []

    own_mass = view.own_mass_kg or DEFAULT_MASS_KG
    opp_mass = _est_mass(view, nearest)
    strength = _skill(view, 'strength')
    blocking = _skill(view, 'blocking')
    agility = _skill(view, 'agility')
    balance = _skill(view, 'balance')
    size_adv = (own_mass * (.5 + .5 * strength)) / max(1., opp_mass * .85)

    ux, uy = _unit(nearest.x - view.x, nearest.y - view.y)
    rx, ry = -uy, ux
    # Push target: drive opponent away from our intended aim (or away from ball in a contest).
    goal_aim = base.aim if base.aim is not None else (view.x + view.attack_sign * 4., view.y)
    away_aim = (round(_clamp(view.x + rx * OFFBALL_SEPARATE_M), 3),
                round(_clamp(view.y + ry * OFFBALL_SEPARATE_M, 2., 98.), 3))

    push_val = base_value + .25 + .65 * (size_adv - .90) + .25 * blocking
    stab_val = base_value + .20 + .55 * (agility - .60) + .20 * blocking
    avoid_val = base_value + .15 + .50 * max(0., 1.0 - size_adv) + .25 * (agility - .55)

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
        jockey_val = base_value + .40 + .50 * balance + .35 * (size_adv - .85)
        options.append(Option(replace(proposed(base, 'pursue', nearest.entity, goal_aim),
                                      contact='hip_jockey', technique='hip_jockey'),
                              round(jockey_val, 6), owner, 'contact:hip_jockey'))
    return options
