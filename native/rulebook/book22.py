"""Field Manual v2.2. Tables in attack-relative coordinates, before reflection."""
from dataclasses import dataclass

LETTERS = 'ABCDEFGHJ'
SET = '10-1-0 Set'


@dataclass(frozen=True)
class Sheet:
    rails: tuple
    runner: str
    stagger: str = ''
    depth: int = 4

    def spots(self, line, sign, mirror):
        side = sign if mirror == 'N' else -sign
        return tuple((line-sign*(self.depth if k in self.stagger else 1), 50+side*(y-50))
                     for k,y in zip(LETTERS,self.rails,strict=True))


SHEETS = {
    '45 Bunch': Sheet((55,57,59,61,63,45,43,41,39),'E'),
    '45 Spread': Sheet((55,63,71,80,90,45,36,24,10),'B'),
    '45 Trips': Sheet((55,63,77,80,83,45,42,39,13),'B'),
    '45 Stack': Sheet((55,65,74,75,88,45,34,24,23),'D','DJ'),
    '45 Split': Sheet((56,64,72,81,90,44,35,24,11),'A','AF'),
    '36 Bunch': Sheet((55,57,59,61,63,65,45,42,39),'F'),
    '36 Spread': Sheet((55,63,70,77,84,92,45,29,10),'B'),
    '36 Trips': Sheet((55,63,71,79,82,85,45,40,13),'B'),
    '36 Stack': Sheet((55,64,72,73,84,85,45,26,25),'D','DFJ'),
    '36 Split': Sheet((56,64,70,77,84,92,44,30,12),'A','AG'),
    '36 Twin': Sheet((55,58,61,78,81,84,45,30,12),'B','BE',3),
}


def name(form, mirror):
    return form if form=='OPEN' or mirror=='N' else form[1]+form[0]+form[2:]


def physical(mirror, sign):
    return mirror if sign>0 else {'N':'M','M':'N'}[mirror]


ANCHOR = '4-4-3 Anchor Match'
TILT = '5-3-3 Tilt Lock'
HINGE = '4-4-3 Hinge Carry'
OVER = '5-3-3 Over (no exchange)'
FRONTS = {
    ANCHOR: ((50,50,56,64,71,78,89,44,35,24,12), (6,10,6,6,10,15,15,6,10,10,15)),
    TILT: ((50,54,57,64,73,81,90,44,36,26,12), (6,10,6,6,6,10,15,6,10,15,15)),
    HINGE: ((50,50,56,63,70,77,84,92,44,30,12), (6,10,6,6,10,15,10,15,6,10,15)),
    OVER: ((50,53,56,62,69,77,84,92,44,30,12), (6,10,6,6,6,15,10,15,6,10,15)),
}


def legal(kind, distance, switches):
    from . import playbook as book
    attacks = [(form,p,m) for form in (*SHEETS,'OPEN') for p,e in book.OFFENCE.items()
               if (not e.requires or e.requires in switches)
               and (form!='OPEN' or p not in book.MOTION_PLAYS)
               and (p!='JET' or kind=='scrim' and distance==10)
               and (p!='VERT' or distance>10) for m in 'NM']
    old, defence = book.legal_calls(kind,distance,set(switches)-{'playbook22'})
    attacks.extend(('45 Bunch',p,m) for _,p,m in old if p in book.MANUAL)
    calls = [(SET if a=='SET' else a,s,p) for a,s,p in defence]
    calls.extend((a,'CHECK','ARCHER_DEFAULT') for a in ('BASE','STRENGTH'))
    if 'playbook22_attacks' in switches:
        from .attacks import CARDS
        attacks.extend((card.form,name,m) for name,card in CARDS.items() for m in 'NM')
    return tuple(attacks),tuple(calls)


def check(lanes, sid, rid, posture):
    """Resolve from visible rails only, including an unstructured OPEN picture."""
    ids = [p for p in lanes if p not in (sid,rid)]
    count = sum(lanes[p]>50 for p in ids)
    side = 1 if count>4 else -1
    six = max(count,sum(lanes[p]<50 for p in ids))>=6
    ranked = sorted(ids,key=lambda p:(side*(lanes[p]-50),p))
    weak = 3 if six else 4
    order = (sid,rid,*ranked[weak:],*reversed(ranked[:weak]))
    front = ((HINGE if six else ANCHOR) if posture=='BASE' else
             (OVER if six else TILT) if posture=='STRENGTH' else posture)
    return front,side,order


def positions(front, side, line, sign, distance, zone):
    ys, depths = FRONTS[front]
    def depth(d):
        if distance-1 < zone+10:
            return zone+((6,10,15).index(d)+1)*(distance-1-zone)/3
        return d+zone-5
    return [(line+sign*depth(d),50+side*(y-50)) for y,d in zip(ys,depths,strict=True)]


def front_job(play, pid, view, tracks):
    """Use own mark, front assignment and perceived breaks only."""
    from .. import cognition_rb3 as rb
    from ..play_options import MAN_HELP_M
    from math import hypot
    n = play.numbers[pid]
    mark = play.marks[pid]
    pos = play.fallback[pid]
    seen = {t.entity:t for t in tracks}
    target = seen.get(mark)
    carrier = seen.get(view.signals.direct_holder)
    if play.front==OVER or not target or mark==view.signals.direct_holder:
        return 'MAN',mark,pos
    deep = FRONTS[play.front][1][n-1]==15
    if play.front==HINGE and n>=9:
        return 'LOCK',mark,pos
    if deep:
        return 'CAP',mark,pos
    # Anchor's inside help and Hinge's slow-down require time to recover
    # to the original receiver before he could clear the helper's cushion.
    if carrier and play.front in (ANCHOR,HINGE):
        outside = abs(carrier.y-50)>abs(pos[1]-50)
        near = hypot(carrier.x-view.x,carrier.y-view.y)<=MAN_HELP_M
        if outside and near:
            back = rb.typical_time_to(carrier,target.x,target.y,rb.acquisition_reach(view),view)
            clear = rb.typical_time_to(target,pos[0],pos[1],0.,view)
            if back<=clear:
                return 'MAN',mark,pos
    # Leverage to turn the edge inside. Tilt keeps 2 on R, even on decoys.
    side = 0
    if play.front==ANCHOR and n in (3,4,8) or play.front==TILT and n==2:
        side = play.flank*(-1 if n==8 else 1)
    beaten = (target.x-view.x)*view.attack_sign<0
    if beaten and play.front in (TILT,HINGE):
        side = -1 if target.y>50 else 1
    if side:
        from ..play_options import goal_side, MAN_STANDOFF_M
        x,y = goal_side(view,target)
        return 'LEVERAGE',mark,(x,min(95.,max(5.,y+side*MAN_STANDOFF_M)))
    return 'LOCK',mark,pos


def archer_options(command, tracks, holder, options, sign):
    """General-call shot priorities inside the already legal menu. Never replace a pending shot."""
    from math import hypot
    from ..play_options import MAN_HELP_M
    _,front,(flank,numbers,pairs) = command
    by_number = dict(numbers)
    markers = dict(pairs)
    def classify(pid):
        t = tracks.get(pid)
        if not t:
            return 'ordinary'
        def beyond(n):
            q = tracks.get(by_number[n])
            return q and sign*(t.x-q.x)<0
        if front==ANCHOR:
            marker = tracks.get(markers.get(pid))
            if (marker and sign*(marker.x-t.x)<=0 and
                    hypot(t.x-marker.x,t.y-marker.y)<=MAN_HELP_M):
                return 'save'
            if pid==holder and beyond(2):
                return 'prefer'
        elif front==TILT and pid==holder:
            if sign*t.vx>=0:
                return 'save'
            if flank*(t.y-50)<0 and beyond(9):
                return 'prefer'
        elif front==HINGE and pid==holder:
            a,b = (tracks.get(by_number[n]) for n in (4,5))
            if (t.y-50)*t.vy>0 and abs(t.vy)>abs(t.vx):
                return 'save'
            if a and b and (a.y-t.y)*(b.y-t.y)<0:
                return 'prefer'
        return 'ordinary'
    choices = [(o,classify(o.intent.target)) for o in options]
    return [o for o,k in choices if k=='prefer'] or [o for o,k in choices if k!='save']
