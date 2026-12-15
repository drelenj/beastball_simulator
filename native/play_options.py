"""Belief-only options with play jobs. The caller owns Menu selection.

RB-3.44 additions (each gated by config switch, default OFF):
- `lane_plays`: LANE_SEAL_IN, LANE_SEAL_OUT, LANE_LEAD, LANE_DOUBLE directives
- `lane_reading`: belief-based carrier gap-reading option on the carry_value scale
- `quick_game`: QUICK_ROUTE directive and early-window quick_pass_option
"""
from . import pass_range as passes
from math import hypot

from . import cognition_rb3 as RB

DIRECTIVE_VALUE = 3.5
MAN_STANDOFF_M = 2.
MAN_HELP_M = 5.
ZONE_MARK_M = 10.
ZONE_HELP_M = 12.5

# RB-3.44 Lane-blocking & lane-reading constants
LANE_THREAT_DEPTH_M = 14.0        # Look ahead along the lane for defenders to seal/lead
LANE_THREAT_WIDTH_M = 8.0         # Lateral search band beside the lane edge
LANE_READ_DEPTH_M = 12.0          # Forward lookahead distance for candidate carrier gaps
LANE_READ_OFFSETS_M = (-8.0, -4.0, 0.0, 4.0, 8.0)
LANE_WIDTH_WEIGHT = .15           # Modest corridor-width clarity term on carry_value scale
LANE_CALLED_BONUS = .35           # Small coordination tie-breaker when called lane is open (>=5 m)
LANE_CORRIDOR_CAP_M = 4.0

# RB-3.44 Quick-game constants
QUICK_WINDOW_MS = 1500            # Quick-pass read window after securing the snap
QUICK_MIN_OPEN_M = 2.6            # Minimum defender separation to qualify as quick open look
QUICK_MAX_DIST_M = 22.0           # Maximum quick-game pass distance (short/intermediate rhythm throws)
QUICK_MIN_CLEAR_M = 1.35          # Minimum arrival clearance to avoid quick-game interceptions
QUICK_TIMING_BONUS = .65          # Modest rhythm advantage for hitting a quick receiver in stride


def switch_enabled(view, name):
    return bool(name in getattr(view, 'paired_fixes', ()) or getattr(view, name, False))


def goal_side(view, track):
    goal = view.own_goal_x
    dx,dy = goal-track.x,50.-track.y
    distance = hypot(dx,dy)
    scale = min(MAN_STANDOFF_M/distance,1.) if distance else 0.
    return track.x+dx*scale,track.y+dy*scale


def jet_exchange_option(view, tracks, base):
    from math import dist
    from .prism_core import Option, proposed
    from .rulebook.handoff_block import handoff_delay_ms
    from .rulebook.plays import JET_TOSS_AIM_S
    from .turnovers import projected

    directive = getattr(view,'play_directive',None)
    if not directive or directive[0] != 'JET_EXCHANGE' or view.body is None:
        return None
    runner = next((t for t in tracks if t.entity==directive[1] and t.team==view.team),None)
    if runner is None or (runner.entity,'red') in getattr(view,'status_indicators',()):
        return None
    delay = handoff_delay_ms(dict(view.own_skills).get('ball_handling',.7))/1000.
    release_xy = view.x+view.body.vx*delay,view.y+view.body.vy*delay
    reach = view.body.reach+dict(view.body_reach).get(runner.entity,view.body.reach)
    runner_height = dict(view.body_height).get(runner.entity,view.body.height)
    hand_height = view.body.z+.62*view.body.height
    contact = projected(runner,view,delay)
    gap = dist((*release_xy,hand_height),(*contact,.62*runner_height))
    if view.rb3_handoff_block_enabled and gap <= reach+.1075:
        intent = proposed(base,'handoff',runner.entity,technique='jet_handoff')
    else:
        if hypot(runner.vx,runner.vy)<1.:
            return None
        chest = .60*runner_height
        aim = projected(runner,view,delay+JET_TOSS_AIM_S)
        distance = dist((*release_xy,hand_height),(*aim,chest))
        speed = distance/JET_TOSS_AIM_S*1.04+.2
        if distance<.05 or speed>view.max_throw_speed:
            return None
        intent = proposed(base,'pass',runner.entity,aim,speed=speed,height=chest,technique='jet_toss')
    return Option(intent,DIRECTIVE_VALUE,'playmaking','play:JET_EXCHANGE')


def _corridor_clearance(view, opps, aim):
    """Minimum lateral separation (m) from believed opponents along the first 10 m of (view -> aim)."""
    if not opps:
        return LANE_CORRIDOR_CAP_M
    dx, dy = aim[0] - view.x, aim[1] - view.y
    length = hypot(dx, dy)
    if length < 1e-6:
        return 0.0
    ux, uy = dx / length, dy / length
    span = min(length, 10.0)
    best = LANE_CORRIDOR_CAP_M
    for o in opps:
        proj = (o.x - view.x) * ux + (o.y - view.y) * uy
        if -1.0 <= proj <= span + 2.0:
            lat = abs((o.x - view.x) * (-uy) + (o.y - view.y) * ux)
            best = min(best, lat)
    return best


def lane_reading_option(view, belief, tracks, base):
    """RB-3.44 belief-only carrier gap-reading option, scaled identically to carry_value.

    Evaluates the called lane (if any) plus 5 geometric gap rays ahead. Returns
    one Option competing directly inside prism_core.carrier()'s menu so decision
    ratings control read QUALITY (error width 0.75 * (1 - r)), never tendency.
    """
    from .prism_core import Option, proposed

    if not switch_enabled(view, 'lane_reading') or not view.holds_ball or view.role != 'field':
        return None
    opps = [t for t in tracks if t.team not in (view.team, 'ball') and t.role != 'archer']
    sign = view.attack_sign
    candidates = []
    directive = getattr(view, 'play_directive', None)
    called_y = None
    if directive and directive[0] == 'LANE_CARRY' and len(directive[2]) >= 2:
        called_y = directive[2][1]
        aim_x = max(4.0, min(96.0, view.x + sign * LANE_READ_DEPTH_M))
        candidates.append((round(aim_x, 3), round(max(6.0, min(94.0, called_y)), 3), True))
    for dy in LANE_READ_OFFSETS_M:
        dx_ray = max(4.0, (LANE_READ_DEPTH_M * LANE_READ_DEPTH_M - dy * dy) ** 0.5)
        aim_x = max(4.0, min(96.0, view.x + sign * dx_ray))
        aim_y = max(6.0, min(94.0, view.y + dy))
        candidates.append((round(aim_x, 3), round(aim_y, 3), False))

    best_opt = None
    best_key = None
    for aim_x, aim_y, is_called in candidates:
        aim = (aim_x, aim_y)
        if RB.rb319_has(view, 'A2'):
            aim = RB.keep_in(view, aim)
        val, free_m = RB.carry_value(view, opps, aim)
        width_clear = _corridor_clearance(view, opps, aim)
        # D3: neutralize 5-ray selection inflation with detour + baseline offset so gap reading steers carries without suppressing passes.
        detour_cost = 0. if is_called else .04 * abs(aim[1] - view.y) + .05
        menu_val = val - detour_cost + (.08 if is_called and (free_m >= 5.0 or width_clear >= 2.5) else 0.)
        rank_score = menu_val + LANE_WIDTH_WEIGHT * (min(LANE_CORRIDOR_CAP_M, width_clear) - 1.5)
        if is_called and (free_m >= 5.0 or width_clear >= 2.5):
            rank_score += LANE_CALLED_BONUS
        key = (round(rank_score, 6), round(free_m, 6), -abs(aim[1] - 50.0), aim[0], aim[1])
        if best_key is None or key > best_key:
            best_key = key
            label = 'carry_lane_called' if is_called else 'carry_lane_gap'
            best_opt = Option(proposed(base, 'carry', aim=aim), round(menu_val, 6), 'playmaking', label)
    return best_opt


def quick_pass_option(view, belief, tracks, base):
    """RB-3.44 quick-game pass option to the most open short route within 1.5 s of snap."""
    from .prism_core import Option, proposed

    if not switch_enabled(view, 'quick_game') or not view.holds_ball or view.role != 'field':
        return None
    directive = getattr(view, 'play_directive', None)
    if not directive or directive[0] not in ('QUICK_READ','LEVELS','COUNTER'):
        return None
    held_ms = getattr(view, 'own_control_ms', None)
    if held_ms is not None and held_ms > QUICK_WINDOW_MS:
        return None
    if directive[0]=='LEVELS':
        line,side,b,c,f = directive[2]
        order = levels_order(view,tracks,line,side,b,c,f)
    elif directive[0]=='COUNTER':
        order = (directive[2][-1],) if counter_direction(view,tracks)=='strong' else ()
    else:
        order = directive[2]
    route_ids = set(order or ())
    if not route_ids:
        return None
    opps = [t for t in tracks if t.team not in (view.team, 'ball') and t.role != 'archer']
    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light == 'red'}
    mates = sorted(
        (t for t in tracks if t.team == view.team and t.role == 'field'
         and t.entity in route_ids and t.entity != view.athlete and t.entity not in protected),
        key=lambda t: t.entity
    )
    if not mates:
        return None
    pressured = RB.is_pressured(view, opps)
    sign = view.attack_sign
    best = None
    best_key = None
    from . import paired_policy as paired
    from .ladder import pass_target
    from .throw_speed import release_speed
    from .turnovers import projected
    from .prism_core import Aim
    release_s = RB.release_time_s(view)
    threats = paired.opponents(view, tracks) if paired.enabled(view, 'arrival_lane') else opps
    for mate in mates:
        sep = min((hypot(o.x - mate.x, o.y - mate.y) for o in threats), default=10.0)
        if not paired.enabled(view,'reach_by_ability') and (sep < QUICK_MIN_OPEN_M):
            continue
        dx, dy = mate.x - view.x, mate.y - view.y
        dist = hypot(dx, dy)
        if not passes.allows(view,dist,RB.PASS_MIN_M,RB.PASS_MAX_M,quick=True) or dist>QUICK_MAX_DIST_M and not paired.enabled(view,'reach_by_ability'):
            continue
        # D2: lead the moving quick receiver using projected belief velocity (accounting for sensor latency).
        speed = (pass_target(view, mate.entity, dist) if paired.enabled(view, 'pass_speed')
                 else release_speed(dist, view.max_throw_speed if paired.enabled(view, 'arrival_lane') else 120.))
        # Use full crisp pass_target speed (capped only at 48 m/s) so defenders cannot jump the throw mid-flight.
        speed = speed if paired.enabled(view,'throw_speed_search') else min(speed, 48.0)
        lead_s = release_s + dist / max(18.0, speed)
        if paired.enabled(view, 'projected_beliefs'):
            px, py = projected(mate, view, lead_s)
        else:
            px, py = mate.x + mate.vx * lead_s, mate.y + mate.vy * lead_s
        aim_x = round(max(6.0, min(94.0, px)), 3)
        aim_y = round(max(8.0, min(92.0, py)), 3)
        led_aim = (aim_x, aim_y)
        if not paired.enabled(view,'reach_by_ability') and (min(aim_x, 100. - aim_x, aim_y, 100. - aim_y) < 7.5):
            continue
        # Verify receiver is also open at the projected catch point (not running straight into a defender).
        aim_sep = min((hypot(o.x + o.vx * lead_s - aim_x, o.y + o.vy * lead_s - aim_y) for o in threats), default=10.0)
        if not paired.enabled(view,'reach_by_ability') and (aim_sep < QUICK_MIN_OPEN_M):
            continue
        margin = (paired.arrival_clearance(view, led_aim, speed, 1.5, threats)
                  if paired.enabled(view, 'arrival_lane') else RB.lane_margin(view, Aim(*led_aim), threats, speed, release_s))
        lane_m = RB.lane_margin(view, Aim(*led_aim), threats, speed, release_s)
        if not paired.enabled(view,'reach_by_ability') and (margin < QUICK_MIN_CLEAR_M or lane_m < 1.1):
            continue
        gain = max(RB.GAIN_MIN_M, min(RB.GAIN_MAX_M, sign * (aim_x - view.x)))
        val = RB.PASS_BASE + RB.PASS_GAIN_W * gain + RB.PASS_CLEAR_W * (min(margin, 10.) - RB.PASS_CLEAR_BASE)
        score = val + QUICK_TIMING_BONUS + .10 * min(3.0, aim_sep - QUICK_MIN_OPEN_M)
        if paired.enabled(view,'reach_by_ability'):
            score-=RB.PASS_DIST_W*max(0.,dist-QUICK_MAX_DIST_M)
            score-=max(0.,QUICK_MIN_CLEAR_M-margin,1.1-lane_m)
        if passes.active(view):
            if not passes.reachable(view,hypot(aim_x-view.x,aim_y-view.y),speed):
                continue
            score=passes.adjust(score,view,mate.entity,dist,speed)
        if paired.enabled(view,'ep_currency'):
            from .ep_currency import price
            launch = proposed(base,'pass',mate.entity,led_aim,technique='quick_led')
            priced = price(view,tracks,[Option(launch,0.,'playmaking',f'play:QUICK:{mate.entity}')],{})
            if priced[0].intent.kind != 'pass':
                continue
            score=priced[0].value
        key = (round(score, 6), round(sep, 6), mate.entity)
        if directive[0]=='LEVELS':
            key = (-order.index(mate.entity),*key)
        if best_key is None or key > best_key:
            best_key = key
            best = Option(proposed(base, 'pass', mate.entity, led_aim, speed=round(speed, 3), height=1.5, technique='quick_led'),
                          round(score, 6), 'playmaking', f'play:QUICK:{mate.entity}')
    return best


def pass_nearby(view, belief, tracks):
    """Infer a likely receiver from the observed course and projected tracks."""
    course = belief.ball_course
    status = getattr(getattr(view,'signals',None),'ball_status',None)
    if course is None or not (status == 'pass_in_flight' or status is None and view.recognized_ball == 'pass'):
        return False
    from .turnovers import projected_course
    age = max(0., (view.delivered_ms-course.captured_ms)/1000.)
    horizon = min(1., max(0., RB.flight_horizon(course)-age))
    x0, y0 = projected_course(course, view, 0.)
    x1, y1 = projected_course(course, view, horizon)
    dx, dy = x1-x0, y1-y0
    reaches = dict(getattr(view, 'body_reach', ()))
    candidates = []
    for t in tracks:
        if t.team in (view.team,'ball') or t.role != 'field':
            continue
        # Closest approach to the ball in relative space, using only observed velocity.
        vx, vy = dx-t.vx*horizon, dy-t.vy*horizon
        length2 = vx*vx+vy*vy
        f = max(0., min(1., ((t.x-x0)*vx+(t.y-y0)*vy)/length2)) if length2 else 0.
        separation = hypot(t.x-x0-f*vx, t.y-y0-f*vy)
        if separation <= reaches.get(t.entity,1.25)+.45:
            candidates.append((f,separation,t.entity,hypot(t.x-view.x,t.y-view.y)))
    return bool(candidates and min(candidates)[-1] <= MAN_HELP_M)


def _lane_directive(view, tracks, base, job, spec):
    """Execute LANE_LEAD, LANE_SEAL_IN, LANE_SEAL_OUT or LANE_DOUBLE from belief tracks."""
    from .prism_core import Option, proposed

    line_x, lane_y, sign, edge_sign = spec
    rivals = [t for t in tracks if t.team not in (view.team, 'ball') and t.role == 'field']
    protected = {pid for pid, light in getattr(view, 'status_indicators', ()) if light in ('red', 'amber')}
    legal_rivals = [t for t in rivals if t.entity not in protected
                    and not RB.C.in_own_zone(t.team, t.x, t.y, view)]

    if job == 'LANE_LEAD':
        # Lead upfield along the lane axis; block the nearest threat in the lane corridor.
        ahead_x = max(2.0, min(98.0, max(view.x, line_x) + sign * 8.0 if sign > 0 else min(view.x, line_x) + sign * 8.0))
        lane_threats = [t for t in legal_rivals
                        if sign * (t.x - view.x) >= -1.5
                        and abs(t.x - view.x) <= LANE_THREAT_DEPTH_M
                        and abs(t.y - lane_y) <= 4.5]
        target = min(lane_threats, key=lambda t: (hypot(t.x - view.x, t.y - lane_y), t.entity), default=None)
        if target is None:
            return Option(proposed(base, 'support', aim=(round(ahead_x, 3), round(lane_y, 3))),
                          DIRECTIVE_VALUE, 'playmaking', 'play:LANE_LEAD'), True
        protect_pt = (round(max(1.0, min(99.0, target.x - sign * 1.5)), 3), round(lane_y, 3))
        return Option(proposed(base, 'block', target.entity, protect_pt),
                      DIRECTIVE_VALUE, 'playmaking', 'play:LANE_LEAD'), True

    if job == 'LANE_DOUBLE':
        # Both double-teamers target the single most dangerous interior threat near the lane mouth.
        anchor_x = line_x + sign * 4.0
        threats = [t for t in legal_rivals
                   if abs(t.x - anchor_x) <= LANE_THREAT_DEPTH_M and abs(t.y - lane_y) <= LANE_THREAT_WIDTH_M]
        target = min(threats, key=lambda t: (hypot(t.x - anchor_x, t.y - lane_y), t.entity), default=None)
        if target is None:
            aim = (round(max(2.0, min(98.0, anchor_x)), 3), round(lane_y, 3))
            return Option(proposed(base, 'support', aim=aim), DIRECTIVE_VALUE, 'playmaking', 'play:LANE_DOUBLE'), True
        protect_pt = (round(max(1.0, min(99.0, target.x)), 3), round(lane_y, 3))
        return Option(proposed(base, 'block', target.entity, protect_pt),
                      DIRECTIVE_VALUE, 'playmaking', 'play:LANE_DOUBLE'), True

    # LANE_SEAL_IN / LANE_SEAL_OUT: wall the defender threatening this edge OFF the lane.
    inside_dir = -1.0 if lane_y >= 50.0 else 1.0
    side_sign = inside_dir if job == 'LANE_SEAL_IN' else -inside_dir
    anchor_x = line_x + sign * 4.0
    edge_threats = [t for t in legal_rivals
                    if abs(t.x - anchor_x) <= LANE_THREAT_DEPTH_M
                    and (t.y - lane_y) * side_sign >= -1.5
                    and abs(t.y - lane_y) <= LANE_THREAT_WIDTH_M]
    pool = edge_threats or [t for t in legal_rivals if hypot(t.x - anchor_x, t.y - lane_y) <= LANE_THREAT_DEPTH_M]
    target = min(pool, key=lambda t: (hypot(t.x - view.x, t.y - view.y), t.entity), default=None)
    if target is None:
        hold_y = max(2.0, min(98.0, lane_y + side_sign * 2.0))
        return Option(proposed(base, 'support', aim=(round(max(2.0, min(98.0, anchor_x)), 3), round(hold_y, 3))),
                      DIRECTIVE_VALUE, 'playmaking', 'play:' + job), True
    # Protect the lane centreline opposite this defender so the blocker walls him outside the lane.
    protect_pt = (round(max(1.0, min(99.0, target.x)), 3), round(lane_y, 3))
    return Option(proposed(base, 'block', target.entity, protect_pt),
                  DIRECTIVE_VALUE, 'playmaking', 'play:' + job), True


def directive_option(view, belief, tracks, base, record):
    from .prism_core import Option, proposed

    directive = getattr(view,'play_directive',None)
    if not directive:
        return None, True
    job, mark, position = directive
    if job in ('LANE_CARRY', 'QUICK_READ','COUNTER','LEVELS'):
        return None, True  # Handled in carrier() menu via lane_reading_option / quick_pass_option
    if job in ('LANE_LEAD', 'LANE_SEAL_IN', 'LANE_SEAL_OUT', 'LANE_DOUBLE'):
        if not switch_enabled(view, 'lane_plays'):
            return None, True
        return _lane_directive(view, tracks, base, job, position)
    if job == 'QUICK_ROUTE':
        if not switch_enabled(view, 'quick_game'):
            return None, True
        return Option(proposed(base, 'support', aim=position), DIRECTIVE_VALUE, 'playmaking', 'play:QUICK_ROUTE'), True
    carrier_id = (record.get('believed_carrier') or (None,))[0]
    snap_receiver = getattr(view,'snap_flight_receiver',None)
    if snap_receiver:
        carrier_id = snap_receiver[0]
    carrier = next((t for t in tracks if t.entity==carrier_id),None)
    if snap_receiver and carrier is None:
        from .cognition import Track
        pid, team, x, y = snap_receiver
        carrier = Track(pid,team,'field',x,y,0.,0.,view.delivered_ms)
    if job in ('JET_MOTION','JET_FOLLOW','JET_CROSS','JET_RECEIVE'):
        if job == 'JET_FOLLOW':
            t = next((t for t in tracks if t.entity == mark), None)
            if t is not None:
                position = (position[0],t.y)
        kind = 'support' if job == 'JET_CROSS' else 'receive' if job == 'JET_RECEIVE' else 'restart_position'
        return Option(proposed(base,kind,aim=position),DIRECTIVE_VALUE,
                      'defending' if job == 'JET_FOLLOW' else 'playmaking','play:'+job), True
    if job == 'VERT':
        from .rulebook.plays import VERT_STOP_M
        limit = position[1] if len(position)>1 else VERT_STOP_M
        x = view.own_goal_x + view.attack_sign * (100. - limit + .5)
        return Option(proposed(base,'support',aim=(x,position[0])),
                      DIRECTIVE_VALUE,'playmaking','play:VERT'), True
    rivals = [t for t in tracks if t.team not in (view.team,'ball') and t.role=='field']
    if job == 'BLOCK':
        point = (carrier.x,carrier.y) if carrier is not None and carrier.team==view.team else None
        if mark is not None:
            teammate = next((t for t in tracks if t.entity==mark and t.team==view.team),None)
            point = (teammate.x,teammate.y) if teammate is not None else position
        if not point:
            return None, True
        if switch_enabled(view, 'sustained_block') and mark is None and carrier is not None and carrier.team == view.team:
            if view.attack_sign * (carrier.x - view.x) > 4.0 or hypot(carrier.x - view.x, carrier.y - view.y) > 9.0:
                return None, True  # D1(b): carrier is past this blocker; release to escort and cover.
        cx,cy = point
        protected = {pid for pid,light in getattr(view,'status_indicators',()) if light in ('red','amber')}
        threats = [t for t in rivals if t.entity not in protected
                   and (mark is not None or hypot(t.x-cx,t.y-cy)<=RB.BLOCK_FAR_M
                        and RB.ttc_at(view,t,cx,cy)<RB.BLOCK_THREAT_S
                        and not RB.C.in_own_zone(t.team,t.x,t.y,view))]
        target = min(threats,key=lambda t:(hypot(t.x-view.x,t.y-view.y) if mark is not None
                                          else hypot(t.x-cx,t.y-cy),t.entity),default=None)
        if target is None:
            if mark is None:
                return None, True
            # Hold the screening lane when no legal opponent is visible.
            intent = proposed(base,'support',aim=(view.x,view.y))
        else:
            intent = proposed(base,'block',target.entity,point)
        return Option(intent,DIRECTIVE_VALUE,'playmaking','play:BLOCK'), True
    status = getattr(getattr(view,'signals',None),'ball_status',None)
    if (status in ('loose','loose_airborne','loose_ground')
            or status is None and view.recognized_ball == 'loose'
            or belief is not None and pass_nearby(view,belief,tracks)):
        return None, True
    if job in ('FIT','LEVERAGE','CLAIM'):
        if job=='FIT':
            if carrier is None or hypot(carrier.x-view.x,carrier.y-view.y)<=MAN_HELP_M:
                return None,True
            return Option(proposed(base,'pursue',mark,position),DIRECTIVE_VALUE,'defending','play:FIT'),True
        if mark==carrier_id:
            return None,True
        target = next((t for t in rivals if t.entity==mark),None)
        aim = goal_side(view,target) if target and job=='CLAIM' else position
        return Option(proposed(base,'mark',mark,aim),DIRECTIVE_VALUE,'defending','play:'+job),False
    if job in ('READER','COVER'):
        return Option(proposed(base,'position',aim=position),DIRECTIVE_VALUE,'zone_coverage','play:READER'),False
    if job in ('MAN','CAP','LOCK'):
        target = next((t for t in rivals if t.entity==mark),None)
        if carrier_id == mark or job=='MAN' and carrier is not None and hypot(carrier.x-view.x,carrier.y-view.y)<=MAN_HELP_M:
            return None, True
        aim = goal_side(view,target) if target is not None else position
        if job=='CAP' and target:
            aim=(max(1.,min(99.,target.x-view.attack_sign*2*MAN_STANDOFF_M)),target.y)
        return Option(proposed(base,'mark',mark,aim),
                      DIRECTIVE_VALUE,'defending','play:MAN'), False
    ax,ay = position
    target = min(rivals,key=lambda t:(hypot(t.x-ax,t.y-ay),t.entity),default=None)
    nearby = target is not None and hypot(target.x-ax,target.y-ay)<=ZONE_MARK_M
    nearest = carrier is not None and not any(
        (hypot(t.x-carrier.x,t.y-carrier.y),t.entity) <
        (hypot(view.x-carrier.x,view.y-carrier.y),view.athlete)
        for t in tracks if t.team==view.team and t.role=='field' and t.entity!=view.athlete)
    if carrier is not None and (nearest or hypot(carrier.x-ax,carrier.y-ay)<=ZONE_HELP_M):
        return None, True
    return Option(proposed(base,'mark' if nearby else 'position',
                           target.entity if nearby else None,
                           goal_side(view,target) if nearby else position),
                  DIRECTIVE_VALUE,'zone_coverage','play:ZONE'), False


def levels_order(view,tracks,line,side,b,c,f):
    """Inside helper steps up or stays deep. Require two separate windows."""
    by_id={t.entity:t for t in tracks}
    if b in by_id and c in by_id and abs(by_id[b].x-by_id[c].x)<1. and (
            view.own_control_ms or 0)>QUICK_WINDOW_MS/2:
        return (f,)
    helper=min((t for t in tracks if t.team!=view.team and t.role=='field'),
               key=lambda t:hypot(t.y-50-side*15,t.x-line-view.attack_sign*6.5),default=None)
    step=helper and (view.attack_sign*helper.vx<0 or view.attack_sign*(helper.x-line)<6.5)
    return (c,b,f) if step else (b,c,f)


def counter_direction(view,tracks):
    line,side,f,g,d=view.play_directive[2]
    if view.signals.possession_ms<QUICK_WINDOW_MS:
        return 'inside'
    if side*(view.y-50)<1 and (view.own_control_ms or 0)<QUICK_WINDOW_MS/2:
        return 'show'
    weak=min((t for t in tracks if t.team!=view.team and t.role=='field'),
             key=lambda t:hypot(t.x-line-view.attack_sign*5,t.y-50+side*10),default=None)
    frozen=any(i in (f,g) and light=='red' for i,light in view.status_indicators)
    return 'weak' if not weak or (not frozen and side*weak.vy>0) else 'strong'


def counter_option(view,tracks,base):
    from .prism_core import Option, proposed
    direction=counter_direction(view,tracks)
    width={'show':5.,'inside':4.,'weak':-10.,'strong':12.}[direction]
    line,side,*_=view.play_directive[2]
    aim=RB.keep_in(view,(line+view.attack_sign*(1 if direction=='show' else 7),50+side*width))
    return Option(proposed(base,'carry',aim=aim),DIRECTIVE_VALUE,'playmaking','play:COUNTER:'+direction)


def zone_entry(carrier, anchor):
    """First intersection of a believed constant-velocity ray and a coverage disc."""
    x,y = carrier.x-anchor[0],carrier.y-anchor[1]
    c = x*x+y*y-ZONE_MARK_M**2
    if c<=0:
        return 0.
    a = carrier.vx**2+carrier.vy**2
    b = x*carrier.vx+y*carrier.vy
    if b>=0 or b*b<a*c:
        return float('inf')
    return (-b-(b*b-a*c)**.5)/a


def zone_job(play, pid, view, belief, job):
    """Local claim memory. Other defenders contribute assignments, never private observations."""
    _,_,anchor = job
    seen = {t.entity:t for t in belief.tracks if t.role=='field'}
    holder = view.signals.direct_holder
    carrier = seen.get(holder)
    ax,ay = anchor
    if not hasattr(play,'claims'):
        play.claims = {}
    previous = play.claims.get(pid)
    candidates = [(t.entity!=previous,hypot(t.x-ax,t.y-ay),t.entity) for t in seen.values()
                  if t.team!=view.team and t.entity!=holder and hypot(t.x-ax,t.y-ay)<=ZONE_MARK_M]
    target = min(candidates)[2] if candidates else None
    if view.signals.ball_status=='pass_in_flight' and belief.ball_course and target:
        from .turnovers import projected_course
        t = seen[target]
        end = projected_course(belief.ball_course,view,max(0.,RB.flight_horizon(belief.ball_course)))
        if hypot(t.x-end[0],t.y-end[1])>ZONE_MARK_M:
            target = None
    play.claims[pid] = target
    if carrier and carrier.team!=view.team:
        entry = zone_entry(carrier,anchor)
        if entry<float('inf'):
            x,y = carrier.x+entry*carrier.vx,carrier.y+entry*carrier.vy
            times = (RB.typical_time_to(seen[q],x,y,RB.opp_reach(view,seen[q]),view)
                     for q,a in play.anchors.items() if q!=pid and q in seen and zone_entry(carrier,a)==0.)
            if entry<min(times,default=float('inf')):
                return 'FIT',holder,(max(1.,min(99.,x)),max(1.,min(99.,y)))
    return ('CLAIM',target,anchor) if target else ('COVER',None,anchor)
