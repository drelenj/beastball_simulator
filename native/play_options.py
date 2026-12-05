"""Belief-only options with play jobs. The caller owns Menu selection."""
from math import hypot

from . import cognition_rb3 as RB

DIRECTIVE_VALUE = 3.5
MAN_STANDOFF_M = 2.
MAN_HELP_M = 5.
ZONE_MARK_M = 10.
ZONE_HELP_M = 12.5


def goal_side(view, track):
    from .rulebook.plays import outside_zone
    goal = view.own_goal_x
    dx,dy = goal-track.x,50.-track.y
    distance = hypot(dx,dy)
    scale = min(MAN_STANDOFF_M/distance,1.) if distance else 0.
    return outside_zone(track.x+dx*scale,track.y+dy*scale,goal,view.zone_radius+.5)


def directive_option(view, belief, tracks, base, record):
    from .prism_core import Option, proposed

    directive = getattr(view,'play_directive',None)
    if not directive:
        return None, True
    job, mark, position = directive
    carrier_id = (record.get('believed_carrier') or (None,))[0]
    carrier = next((t for t in tracks if t.entity==carrier_id),None)
    if job == 'VERT':
        from .rulebook.plays import VERT_STOP_M
        # Aim just past the trigger and short of the attack zone so the
        # stock zone guard leaves the runner's original lateral rail intact.
        x = view.own_goal_x + view.attack_sign * (100. - VERT_STOP_M + .5)
        return Option(proposed(base,'support',aim=(x,position[0])),
                      DIRECTIVE_VALUE,'playmaking','play:VERT'), True
    rivals = [t for t in tracks if t.team not in (view.team,'ball') and t.role=='field']
    if job == 'BLOCK':
        if carrier is None or carrier.team!=view.team:
            return None, True
        protected = {pid for pid,light in getattr(view,'status_indicators',()) if light in ('red','amber')}
        threats = [t for t in rivals if t.entity not in protected
                   and hypot(t.x-carrier.x,t.y-carrier.y)<=RB.BLOCK_FAR_M
                   and RB.ttc_at(view,t,carrier.x,carrier.y)<RB.BLOCK_THREAT_S
                   and not RB.C.in_own_zone(t.team,t.x,t.y,view)]
        target = min(threats,key=lambda t:(hypot(t.x-carrier.x,t.y-carrier.y),t.entity),default=None)
        if target is None:
            return None, True
        return Option(proposed(base,'block',target.entity,(carrier.x,carrier.y)),
                      DIRECTIVE_VALUE,'playmaking','play:BLOCK'), True
    if job == 'MAN':
        target = next((t for t in rivals if t.entity==mark),None)
        if carrier is not None and carrier_id==mark:
            return None, True
        help_allowed = carrier is not None and hypot(carrier.x-view.x,carrier.y-view.y)<=MAN_HELP_M
        aim = goal_side(view,target) if target is not None else position
        return Option(proposed(base,'mark',mark,aim),
                      DIRECTIVE_VALUE,'defending','play:MAN'), help_allowed
    ax,ay = position
    target = min(rivals,key=lambda t:(hypot(t.x-ax,t.y-ay),t.entity),default=None)
    nearby = target is not None and hypot(target.x-ax,target.y-ay)<=ZONE_MARK_M
    nearest = carrier is not None and not any(
        (hypot(t.x-carrier.x,t.y-carrier.y),t.entity) <
        (hypot(view.x-carrier.x,view.y-carrier.y),view.athlete)
        for t in tracks if t.team==view.team and t.role=='field' and t.entity!=view.athlete)
    press = carrier is not None and (nearest or hypot(carrier.x-ax,carrier.y-ay)<=ZONE_HELP_M)
    return Option(proposed(base,'mark' if nearby else 'position',
                           target.entity if nearby else None,
                           goal_side(view,target) if nearby else position),
                  DIRECTIVE_VALUE,'zone_coverage','play:ZONE'), press
