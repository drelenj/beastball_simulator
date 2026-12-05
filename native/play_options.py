"""Belief-only options with play jobs. The caller owns Menu selection."""
from math import hypot

from . import cognition_rb3 as RB

DIRECTIVE_VALUE = 3.5
MAN_STANDOFF_M = 2.
MAN_HELP_M = 5.
ZONE_MARK_M = 10.
ZONE_HELP_M = 12.5


def goal_side(view, track):
    goal = view.own_goal_x
    dx,dy = goal-track.x,50.-track.y
    distance = hypot(dx,dy)
    scale = min(MAN_STANDOFF_M/distance,1.) if distance else 0.
    return track.x+dx*scale,track.y+dy*scale


def shovel_option(view, tracks, base):
    from .cognition import in_own_zone
    from .prism_core import Option, proposed
    from .rulebook.plays import JET_TARGET_RANGE_M

    directive = getattr(view,'play_directive',None)
    if not directive or directive[0] != 'JET_SHOVEL':
        return None
    jet = next((t for t in tracks if t.entity == directive[1] and t.team == view.team), None)
    if jet is None:
        return None
    distance = hypot(jet.x-view.x, jet.y-view.y)
    if not .4 <= distance <= JET_TARGET_RANGE_M:
        return None
    # A low, short delivery. Use the standard motor Touch path for realised speed.
    speed = min(view.max_throw_speed, max(8., 2.5*distance))
    flight = distance/speed
    from .prism_registry import forecast_factor
    ratings = dict(view.registry_ratings)
    horizon = (flight+view.pass_release_ms/1000.)*forecast_factor(ratings.get('playmaking',.7))
    aim = (max(1.,min(99.,jet.x+jet.vx*horizon)),max(1.,min(99.,jet.y+jet.vy*horizon)))
    if in_own_zone(view.team,*aim,view) and not in_own_zone(view.team,view.x,view.y,view):
        return None
    return Option(proposed(base,'pass',jet.entity,aim,speed=speed,height=1.4,technique='jet_shovel'),
                  DIRECTIVE_VALUE,'playmaking','play:JET_SHOVEL')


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


def directive_option(view, belief, tracks, base, record):
    from .prism_core import Option, proposed

    directive = getattr(view,'play_directive',None)
    if not directive:
        return None, True
    job, mark, position = directive
    carrier_id = (record.get('believed_carrier') or (None,))[0]
    snap_receiver = getattr(view,'snap_flight_receiver',None)
    if snap_receiver:
        carrier_id = snap_receiver[0]
    carrier = next((t for t in tracks if t.entity==carrier_id),None)
    if snap_receiver and carrier is None:
        from .cognition import Track
        pid, team, x, y = snap_receiver
        carrier = Track(pid,team,'field',x,y,0.,0.,view.delivered_ms)
    if job in ('JET_MOTION','JET_FOLLOW','JET_CROSS'):
        if job == 'JET_FOLLOW':
            t = next((t for t in tracks if t.entity == mark), None)
            if t is not None:
                position = (position[0],t.y)
        kind = 'support' if job == 'JET_CROSS' else 'restart_position'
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
    if job == 'MAN':
        target = next((t for t in rivals if t.entity==mark),None)
        if carrier_id == mark or carrier is not None and hypot(carrier.x-view.x,carrier.y-view.y)<=MAN_HELP_M:
            return None, True
        aim = goal_side(view,target) if target is not None else position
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
