"""RB-3.35 belief planning and final contact authorization."""
from dataclasses import dataclass, replace
from math import hypot

from .cognition import Track, registry_rating
from . import prism_registry, geometry

LOST_POSSESSION_VALUE = 0.0


@dataclass(frozen=True)
class PlanningTrack(Track):
    observation: Track
    instinct_gain: float
    anticipation_gain: float


def projected(track, view, t_ahead_s=0.):
    raw = track.observation if isinstance(track, PlanningTrack) else track
    age = max(0., (view.delivered_ms-raw.captured_ms)/1000)
    if isinstance(track, PlanningTrack):
        instinct, anticipation = track.instinct_gain, track.anticipation_gain
    else:
        instinct = prism_registry.forecast_factor(registry_rating(view, 'instinct'))
        anticipation = prism_registry.forecast_factor(registry_rating(view, 'anticipation'))
    elapsed = age*instinct + t_ahead_s*anticipation
    return tuple(max(0., min(100., coordinate + velocity*elapsed))
                 for coordinate, velocity in ((raw.x,raw.vx),(raw.y,raw.vy)))


def planning_belief(view, belief):
    instincts = prism_registry.forecast_factor(registry_rating(view,'instinct'))
    anticipation = prism_registry.forecast_factor(registry_rating(view,'anticipation'))
    tracks = tuple(PlanningTrack(t.entity,t.team,t.role,*projected(t,view),t.vx,t.vy,t.captured_ms,t,instincts,anticipation)
                   for t in belief.tracks)
    by_id = {t.entity:t for t in tracks}
    return replace(view, tracks=tuple(by_id.get(t.entity,t) for t in view.tracks)), replace(belief, tracks=tracks)


def boundary_risk(view, aim):
    """Conservative stopping envelope over the next planned movement segment."""
    body = view.body
    if body is None or aim is None:
        return False
    x,y = aim
    flags = getattr(view,'paired_fixes',())
    radius = (getattr(view,'own_radius',None) or .38) if 'endline_held_ball' in flags else .38
    braking = max(.1, body.braking)
    stop_x = view.x + body.vx*abs(body.vx)/(2*braking)
    stop_y = view.y + body.vy*abs(body.vy)/(2*braking)
    if min(y, stop_y) <= radius or max(y, stop_y) >= 100.-radius:
        return True
    if min(x, stop_x) <= radius or max(x, stop_x) >= 100.-radius:
        if 'boundary_cross_y' in flags or 'endline_held_ball' in flags:
            points = ((view.x,view.y),(x,y),(stop_x,stop_y))
            segments = ((points[0],points[1]),(points[0],points[2])) if 'blitz_boundary_segments' in flags else tuple(zip(points,points[1:]))
            for line, body_plane in ((0.,radius),(100.,100.-radius)):
                for (xa,ya),(xb,yb) in segments:
                    if not ((line==0. and xb<=body_plane<xa) or (line==100. and xa<body_plane<=xb)):
                        continue
                    # Read the actual end plane when the planned centre path
                    # reaches it. Otherwise use the leading body edge.
                    plane = line if min(xa,xb)<=line<=max(xa,xb) else body_plane
                    crossing_y = ya+(yb-ya)*(plane-xa)/(xb-xa)
                    if not geometry.goal_section(crossing_y,.62*body.height,.1075,view.goal_radius):
                        return True
            return False
        return not all(geometry.goal_section(at,.62*body.height,.1075,view.goal_radius)
                       for at in (view.y,y,stop_y))
    return False


def gate_contact(view, belief, intent):
    from .paired_policy import fresh_ball_holder
    if intent.contact not in ('wrap','takedown'):
        return intent
    tracks = tuple(t for t in belief.tracks if 0 <= view.delivered_ms-t.captured_ms <= belief.max_track_age_ms)
    holder = fresh_ball_holder(view,belief,tracks)
    if ('blitz_release_course' in view.paired_fixes and view.release_cue is not None and
            holder == view.release_cue and view.release_cue_ms is not None and
            belief.ball_course is not None and belief.ball_course.captured_ms < view.release_cue_ms):
        if intent.target and intent.aim:
            return replace(intent, kind='mark', contact=None, technique=None)
        return replace(intent, kind='position', aim=(view.x,view.y), target=None, contact=None, technique=None)
    if holder == view.release_cue or view.recognized_ball not in ('held',None):
        holder = None
    if holder is not None and intent.target == holder:
        return intent
    course = belief.ball_course
    if course is not None:
        return replace(intent,kind='pursue',target=None,aim=projected_course(course,view),contact=None,technique=None)
    if intent.target and intent.aim:
        return replace(intent,kind='mark',contact=None,technique=None)
    return replace(intent,kind='scan',target=None,aim=None,contact=None,technique=None)


def projected_course(course, view, t_ahead_s=0.):
    track = Track('BALL','ball','ball',course.x,course.y,course.vx,course.vy,course.captured_ms)
    return projected(track,view,t_ahead_s)
