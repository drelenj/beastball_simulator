"""Release alternatives, in the handler's observation frame. No state access.

The motor uses the low root bracketed by -1.2 and pi/4. Cache a sufficient
bracket using the same material integrator. The exact motor solver resolves
the fringe and short steep trajectories. Risk ranking uses horizontal ETA.
"""
from functools import lru_cache
from math import hypot, sqrt, tan, radians
from .rulebook import ball_material as bm
from .paired_policy import arrival_clearance, enabled
from .ladder import catch_capacity, catch_exponent


@lru_cache(1024)
def bracket(integer_speed,material):
    v=integer_speed/sqrt(2.)
    # Above a +1 m rise on the *descending* limb, even the tallest
    # aperture is bracketed for a normal hand release. Within the first
    # metres the rising limb needs a separate test.
    far=0.
    for _,x,_,z in bm.path((0.,0.,1.6,v,0.,v),material,.1075,20.,.05,hi=150.):
        if z>=2.6:
            far=x
        elif far:
            break
    return far


def feasible(view,d,speed,height=1.6):
    if d<.05 or speed<=0 or speed>view.max_throw_speed:
        return False
    start=.62*view.body.height if view.body else 1.6
    material=view.ball_material
    if not material:
        from .rulebook.config import RulebookConfigV3
        material=bm.params(RulebookConfigV3)
    if 3<=d<=bracket(int(speed),material) and -2<=height-start<=1:
        return True
    return bm.launch_for((0,0,start),(d,0,height),speed,material) is not None


def miss_width(v,d,speed):
    from .roster import throw_error_base_deg
    error=v.ladder_data[7] if len(v.ladder_data)>7 else throw_error_base_deg(dict(v.own_skills).get('throw_accuracy',.7))
    return d*tan(radians(sqrt(3.)*error*speed/67.))


def coverage(radius,width):
    return 1-width/(2*radius) if width<=radius else radius/(2*width)


def pass_speeds(v,target,d):
    from .ladder import pass_target
    if not enabled(v,'throw_speed_search'):
        old=pass_target(v,target,d)
        return (old,) if feasible(v,d,old) else (v.max_throw_speed,)
    teammates,mass=v.ladder_data[4:6]
    cap=catch_capacity(dict(teammates).get(target,.7),.4,mass,v.paired_fixes)
    safe=sqrt(2*cap*(1/9)**(1/catch_exponent(v.paired_fixes))/mass)
    top=v.max_throw_speed
    return tuple(sorted({min(top,max(10.,d/.4)),min(top,safe),top}))


def delivery(v,target,aim,opponents,*,origin=None):
    x,y=origin or (v.x,v.y)
    d=hypot(aim[0]-x,aim[1]-y)
    teammates,mass=v.ladder_data[4:6]
    cap=catch_capacity(dict(teammates).get(target,.7),.4,mass,v.paired_fixes)
    reach=dict(v.ladder_data[6] if len(v.ladder_data)>6 else v.body_reach).get(target,v.body.reach if v.body else 1.)
    best=None
    tries=[]
    for speed in pass_speeds(v,target,d):
        if not feasible(v,d,speed):
            tries.append((speed,'nonconvergent'))
            continue
        margin=arrival_clearance(v,aim,speed,1.6,opponents)
        quality=coverage(reach,miss_width(v,d,speed))
        secure=1/(1+(.5*mass*speed**2/cap)**catch_exponent(v.paired_fixes))
        # A one-reach deficit halves the chance of beating a challenger.
        prob=secure*quality/(1+max(0.,-margin)/reach)
        value=prob/(1+d/speed)
        tries.append((speed,round(value,6),round(margin,5),round(prob,6)))
        if best is None or value>best[0]:
            best=(value,speed,prob,margin)
    return best,tries


def shots(view,tracks,*,model=None):
    from . import cognition_rb3 as rb
    from .turnovers import projected
    from .prism_core import Aim
    gx=100-view.own_goal_x
    keeper=next((t for t in tracks if t.role=='keeper' and t.team!=view.team),None)
    field=tuple(t for t in tracks if t.role=='field' and t.team!=view.team)
    speeds=(view.max_throw_speed*.5,view.max_throw_speed) if enabled(view,'throw_speed_search') else (rb.shot_speed(view),)
    best=None
    limit=view.goal_radius-rb.SHOT_BALL_R_M
    for speed in speeds:
        if speed<=0:
            continue
        time=rb.release_time_s(view)+abs(gx-view.x)/speed
        if keeper:
            ky=projected(keeper,view,time)[1]
            kz=rb.KEEPER_CENTRE_FRAC*dict(view.body_height).get(keeper.entity,view.body.height)
            reach=rb.keeper_lateral_reach(view,keeper)
        for dy in rb.FINISH_DY_M:
            aim=(gx,50.+dy)
            d=hypot(gx-view.x,aim[1]-view.y)
            lane=rb.lane_margin(view,Aim(*aim),field,speed) if field else 10.
            error=miss_width(view,d,speed)
            for z in rb.SHOT_Z_M:
                radius=limit-hypot(dy,z)
                if radius<=0 or not feasible(view,d,speed,z):
                    continue
                km=hypot(aim[1]-ky,z-kz)-reach if keeper else rb.SHOT_MARGIN_CAP
                # One contested aperture cannot veto the others.
                margin=min(km,lane,rb.SHOT_MARGIN_CAP)
                quality=coverage(radius,error)
                score=margin-rb.SHOT_MARGIN_CAP*(1-quality)-time
                if model is not None:
                    from .ep_currency import expectation
                    branches=model.shot(aim,z,speed,lane,km,radius,error,time)
                    score=expectation(branches)
                if best is None or score>best['margin']:
                    best=dict(aim=aim,z=z,margin=score,speed=speed,keeper=km,lane=lane)
                    if model is not None:
                        best['branches']=branches
                        best['loose_probability']=model.loose_probability
    return best


def prepare(view,tracks,choices,record,threats,feedback=()):
    """Collapse alternative launches *before* Menu applies decision noise."""
    from dataclasses import replace
    from . import cognition_rb3 as rb, cognition as c
    pool={}
    search=[]
    for option in choices:
        i=option.intent
        if i.kind=='pass' and i.aim and (not c.in_own_zone(view.team,view.x,view.y,view)
                and c.in_own_zone(view.team,*i.aim,view)):
            continue
        if i.kind in ('pass','handoff') and (i.target,'red') in view.status_indicators:
            continue
        if i.kind=='pass' and i.aim and option.label!='play:JET_EXCHANGE':
            best,tries=delivery(view,i.target,i.aim,threats)
            search.append((i.target,i.aim,tries))
            if best is None:
                mate=next((t for t in tracks if t.entity==i.target),None)
                if not mate or (not c.in_own_zone(view.team,view.x,view.y,view)
                                and c.in_own_zone(view.team,mate.x,mate.y,view)):
                    continue
                i=replace(i,aim=(mate.x,mate.y))
                best,tries=delivery(view,i.target,i.aim,threats)
                search.append((i.target,i.aim,tries))
                if best is None:
                    continue
            _,speed,p,_=best
            option=replace(option,intent=replace(i,speed=speed,height=1.6),
                           value=option.value-abs(option.value)*(1-p))
        if i.kind=='shoot':
            plan=rb.shot_plan(view,tracks)
            if not plan:
                continue
            search.append(('goal',plan['aim'],plan))
            option=replace(option,intent=replace(i,aim=plan['aim'],height=plan['z'],speed=plan['speed']))
        if any(len(f)>3 and f[3]==(i.target,i.aim,option.intent.speed) for f in feedback):
            option=replace(option,value=option.value-.75)
        key=(i.kind,i.target) if i.kind in ('pass','handoff') else option.intent
        if key not in pool or option.value>pool[key].value:
            pool[key]=option
    record['flight_search']=search
    return list(pool.values())
