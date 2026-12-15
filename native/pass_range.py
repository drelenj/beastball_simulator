"""Own launch envelope and expected lateral hand coverage, in SI units."""
from functools import lru_cache
from math import radians, sqrt, tan
from .rulebook import ball_material


def active(view):
    return 'pass_range_by_ability' in getattr(view, 'paired_fixes', ())


@lru_cache(512)
def envelope(speed, material):
    # The engine's flat solution brackets pitch at pi/4. Cache a conservative
    # attainable distance at whole m/s, resolving the fringe at exact speed.
    v = speed/sqrt(2)
    last = 0.
    points = ball_material.path((0.,0.,1.6,v,0.,v),material,.11,20.,.05,hi=150.)
    for _,x,_,z in points[1:]:
        if z<1.6:
            break
        if x>150:
            return x
        last=x
    return last


def reachable(view,distance,speed=None):
    speed=min(view.max_throw_speed,speed if speed is not None else view.max_throw_speed)
    if distance<=envelope(int(speed),view.ball_material):
        return True
    return ball_material.launch_for((0.,0.,1.6),(distance,0.,1.6),speed,view.ball_material) is not None


def allows(view,d,low,high,*,quick=False):
    if 'reach_by_ability' in getattr(view,'paired_fixes',()):
        from .throw_search import feasible
        return feasible(view,d,view.max_throw_speed)
    if not active(view):
        return low<=d<=high
    return d>=3 and reachable(view,d)


def accuracy(view,target,d,speed):
    # Average hand overlap max(0,1-|miss|/reach) under the engine's uniform
    # yaw error, linearised between the two edge rays.
    reach=dict(view.ladder_data[-2]).get(target,dict(view.body_reach).get(target))
    if reach is None:
        return 0.
    spread=d*tan(radians(sqrt(3)*view.ladder_data[-1]*speed/67))
    return 1-spread/(2*reach) if spread<=reach else reach/(2*spread)


def adjust(value,view,target,d,speed):
    if not active(view):
        return value
    return value-abs(value)*(1-accuracy(view,target,d,speed))
