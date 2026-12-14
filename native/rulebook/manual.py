"""V2.2 CHECK. Bind public rails once, then use only the deciding player's tracks."""
from math import hypot
from .plays import role_slots


def bind(play, lanes, sid, rid, mirror, line, sign, row):
    attack, defense = row['owner_manual'].values()
    if not (attack or defense):
        return
    # CHECK reads the visible splits, never the opponent coach's mirror draw.
    wings = [y for pid,y in lanes.items() if pid not in (sid,rid)]
    check = 'M' if sum(y < 50 for y in wings)>4 else 'N'
    strong,weak = role_slots(lanes,sid,rid,check)
    ids = (sid,rid,*strong,*weak)
    if 'labels' in row:
        # In six-strong sets F is the sixth strong rail and G begins the weak side.
        ids = tuple(row['labels']['attack'].values())
    roles = dict(zip('SRABCDEFGHJ',ids,strict=True))
    markers = {mark:i for i,mark in play.marks.items()}
    play.card = dict(attack=attack, defense=defense, roles=roles, markers=markers,
                     line=line, sign=sign, side=1 if check=='N' else -1,
                     calls=row['switch_calls'], sent={}, received=set())
    row['slots'] = dict(attack=roles, defense={str(n):markers[q] for n,q in enumerate(ids,1) if q in markers})


def take(card, pid, tracks, now, latency, unavailable):
    """Two independent take shouts. A single reciprocal swap after both deliveries."""
    a,f = (card['roles'][k] for k in 'AF')
    pair = (card['markers'][a],card['markers'][f])
    if pid not in pair or card.get('swapped') or unavailable.intersection(pair):
        return
    x,y = tracks.get(a),tracks.get(f)
    if not x or not y:
        return
    side = card['side']
    closing = side*x.vy < 0 < side*y.vy
    crossed = side*(x.y-y.y)<=0
    if not closing or abs(x.y-y.y)>10:
        return
    if pid not in card['sent']:
        peer = pair[1-pair.index(pid)]
        card['sent'][pid] = now+latency
        card['calls'].append(dict(event='sent',speaker=pid,listener=peer,ms=now,due=now+latency))
    if crossed and len(card['received'])==2:
        card['swapped']=True
        card['calls'].append(dict(event='executed',ms=now,pair=pair))


def deliver(card, now):
    for speaker,due in card['sent'].items():
        if due<=now and speaker not in card['received']:
            card['received'].add(speaker)
            card['calls'].append(dict(event='received',speaker=speaker,ms=due))


def assignment(play,pid,v,b,default,now,latency,states):
    c = play.card
    if play.start_ms is None and not play.snap_in_flight:
        return default
    roles = c['roles']
    track = {t.entity:t for t in b.tracks}
    frozen = {i for i,light in states if light=='red'}
    line,sg,side = c['line'],c['sign'],c['side']

    def point(depth,width):
        return min(98.,max(2.,line+sg*depth)),50+side*width

    def seen(slot):
        return track.get(roles[slot])

    def depth(t):
        return sg*(t.x-line)

    if pid in play.rails:
        if not c['attack'] or play.attack_ended or pid in play.ended:
            return default
        role = next(k for k,i in roles.items() if i==pid)
        if role=='R' and not v.holds_ball:
            return None
        block = ('BLOCK',roles['R'] if play.snap_in_flight else None,play.receiver_spot)
        if c['attack']=='S9':
            if role=='R':
                return 'LEVELS',None,(line,side,roles['B'],roles['C'],roles['F'])
            spots = {'B':(4,15),'C':(9,15),'E':(12,28),'F':(2,-12)}
        else:
            if role=='R':
                return 'COUNTER',None,(line,side,roles['F'],roles['G'],roles['D'])
            spots = {'D':(4,16),'E':(6,23),'J':(2,-21),'F':(4,-9),'G':(6,-13)}
            if role=='B':
                r=seen('R')
                if not play.snap_in_flight and r and (depth(r)>0 or side*(r.y-50)>2):
                    spots['B']=(-2,-7)
            if role in 'FG' and sg*(v.x-line)>=2:
                return 'BLOCK',roles['R'],point(3,-10)
        return ('QUICK_ROUTE',None,point(*spots[role])) if role in spots else block

    scheme=c['defense']
    if not scheme or scheme=='D2' or pid not in play.marks or pid in play.ended:
        return default
    mark=play.marks[pid]
    role=next(k for k,i in roles.items() if i==mark)
    holder=v.signals.direct_holder
    def match(k):
        return 'MAN',roles[k],play.fallback[pid]
    def guard(d,w):
        return 'ZONE',None,point(d,w)
    def cover(d,w):
        return 'COVER',None,point(d,w)
    if scheme=='D4':
        take(c,pid,track,now,latency,frozen)
        if c.get('swapped') and role in 'AF':
            return match('F' if role=='A' else 'A')
        if role in 'EJ':
            return 'CAP',mark,play.fallback[pid]
    if scheme=='D5':
        if role=='B' and c['markers'][roles['D']] in frozen:
            role='D'
        if role=='C':
            return 'CAP',mark,point(13,18)
        if role=='E' and seen('E') and depth(seen('E'))>=0:
            return match('E')
        if role=='E':
            return cover(3,29)
        if role=='D' and v.signals.ball_status!='pass_in_flight':
            return cover(6,25)
        if role=='D' and v.signals.ball_status=='pass_in_flight':
            return match('D')
        weak=b.last_ball and side*(b.last_ball[1]-50)<0
        if role=='H' and not weak:
            return cover(14,-12)
        lanes={'A':(5,4),'B':(7,10),
               'F':(4 if weak else 8,-9),'G':(4 if weak else 8,-25),
               'H':(14,-12),'J':(15,-30)}
        if role in lanes:
            return guard(*lanes[role])
    if scheme=='D6':
        if role in 'RE' and holder!=mark and not (role=='R' and holder==roles['E']):
            return 'LOCK',mark,play.fallback[pid]
        if role=='R' and holder==roles['E']:
            return cover(4,0)
        if role=='D':
            if c['markers'][roles['E']] in frozen:
                return match('E')
            if seen('E') and side*(seen('E').y-50)<0:
                deep=max((k for k in 'ABCD' if seen(k)),key=lambda k:depth(seen(k)),default='D')
                return match(deep)
        if role=='S' and holder!=mark:
            return guard(4,0)
    if scheme=='D7':
        s=seen('S')
        free=s and depth(s)>1
        if role=='S':
            threats=[t for t in track.values() if t.team==play.attack and t.role=='field'
                     and abs(t.y-50)<10 and depth(t)>0]
            if free or len(threats)>1:
                return match('S')
            if threats:
                target=threats[0]
                passer=track.get(holder)
                clear=False
                if passer:
                    dx,dy=target.x-passer.x,target.y-passer.y
                    length=max(1.,dx*dx+dy*dy)
                    def blocks(t):
                        u=((t.x-passer.x)*dx+(t.y-passer.y)*dy)/length
                        return 0<u<1 and hypot(t.x-passer.x-u*dx,t.y-passer.y-u*dy)<2.
                    clear=not any(blocks(t) for t in track.values() if t.team==v.team)
                if clear or v.signals.ball_status=='pass_in_flight':
                    return 'MAN',target.entity,point(7,0)
            return 'READER',None,point(7,0)
        if role in 'AF' and free:
            other=track.get(c['markers'][roles['F' if role=='A' else 'A']])
            if other and hypot(s.x-v.x,s.y-v.y)<hypot(s.x-other.x,s.y-other.y):
                return match('S')
    return match(role)
