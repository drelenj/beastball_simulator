"""Owner designer v1. Pure recognition shared by offline replay and live handlers.

Attack-relative x and strength-relative y, in SI units. Absent observations
raise KeyError inside a predicate. A failed lookup never satisfies a negation.
"""
from math import dist, hypot


def scan_allowed(spent,age,step,ttc,release,motion):
    return not spent and not motion and age+step<=1500 and ttc>step/1000+release


def wins(margin,remaining=True):
    return margin is not None and margin>=.20 and remaining


def cue_sheet(n,role,s,m,age,step,kept,facts):
    """Emit all cues, including false and unresolved. facts contains only
    observed history and estimates derived from this handler's observations.
    """
    rows=[]
    def f(key):
        if key not in facts or facts[key] is None:
            raise KeyError(key)
        return facts[key]
    def at(a,b):
        return dist(a[:2],b[:2])
    def dot(i,k):
        x,y,v,w=m[i]
        dx,dy=s[k][0]-x,s[k][1]-y
        return (dx*v+dy*w)/hypot(dx,dy) if dx or dy else 0.
    def out(t):
        return t[3]*(1 if t[1]>0 else -1 if t[1]<0 else 0)
    def trail(i,k,g=.5):
        return m[i][0]-s[k][0]<=-g
    def inside(i,k):
        return abs(s[k][1])-abs(m[i][1])>=.5 and (m[i][1]*s[k][1]>=0 or f(('contest',i,k)))
    def outside(i,k):
        return abs(m[i][1])-abs(s[k][1])>=.5 and m[i][1]*s[k][1]>=0
    def pref(i,k,j):
        return at(m[i],s[j])-at(m[i],s[k])>=1.
    def pair(i,k,j):
        return pref(i,k,j) or pref(i,j,k)
    def affects(i,k):
        return at(m[i],s[k])<=4 or f(('contest',i,k))
    def jump(i,k):
        return dot(i,k)>=2 and affects(i,k)
    def commit(i):
        return dot(i,'R')>=2 and (at(m[i],s['R'])<=4 or f(('ttc',i))<=.75)
    def give():
        return f('meet') and f('room')
    def add(action,condition,branch='first'):
        try:
            truth=bool(condition())
            missing=None
        except KeyError as err:
            truth=None
            missing=str(err.args[0])
        rows.append(dict(action=action,branch=branch,true=truth,unknown=missing))

    if role=='B':
        add('E',lambda:jump(6,'D'))
        add('D',lambda:m[6][2]>=1 and not jump(6,'D'))
    elif role=='F':
        add('S',lambda:f(('path',7))<=0,'exit')
    elif role=='S':
        add('J',lambda:True)
    elif n=='Mesh':
        def trade():
            return pref(3,'F','A') and pref(8,'A','F')
        add(0,trade,'counter')
        add('A',lambda:trail(3,'A') and not trade())
        add('F',lambda:.5<=m[3][0]-s['A'][0]<=4 and abs(m[3][1]-f(('catch', 'A'))[1])<=2 and not trade())
        add('A',lambda:m[3][0]-s['A'][0]>4 and not f(('contest',3,'A')) and not trade())
    elif n=='Orbit':
        add('give',lambda:not kept and dot(8,'R')>=1.5 and (out(m[8])<1 or commit(8)) and give())
        add('A',lambda:kept and dot(3,'R')>=1.5,'counter')
        add(5,lambda:True)
    elif n=='Stick':
        def flat():
            return out(m[5])<=-1 and (s['B'][1]-m[5][1])*m[5][3]>0
        add('B',lambda:not kept and out(m[4])>=1 and (not flat() or not f(('contest',5,'B'))))
        add('C',lambda:not kept and flat())
        add(5,lambda:not kept,'counter')
    elif n=='Dagger':
        add('D',lambda:m[5][2]>=1 and s['C'][2]>=1 and abs(m[5][1]-s['C'][1])<=4 and
            at(m[5],s['C'])<=6 and (s['D'][0]>=11 or facts.get('broken',False)) and out(s['D'])<0 and trail(6,'D',1))
        add('B',lambda:inside(6,'D'),'counter')
        add(21,lambda:inside(6,'D'),'counter')
    elif n=='Flood':
        def low():
            x,y,v,w=m[6]
            return (x<=4.5 and abs(y-s['E'][1])<=3 or v<=-1 and dot(6,'E')>0
                    and x+v*step/1000<=4.5 and abs(y+w*step/1000-s['E'][1])<=3)
        add('D',lambda:low() and (m[6][2]<1 or f(('contest',6,'E'))))
        add('E',lambda:m[6][2]>=1 and (not low() or not f(('contest',6,'E'))))
        add('C',lambda:s['C'][0]>=9 and trail(5,'C',1) and f('C_clear'))
    elif n=='Return':
        add('give',lambda:not kept and trail(4,'B') and dot(8,'R')>=1.5 and give())
        add(5,lambda:not kept)
        add('H',lambda:kept and jump(11,'J'),'counter')
        add('J',lambda:kept and s['J'][2]<=-1 and not jump(11,'J') and not f(('contest',11,'J')))
    elif n in ('Switch','Scissors'):
        def both():
            return pref(5,'C','D') and pref(6,'C','D')
        def sorted_pair():
            return pair(5,'C','D') and pair(6,'C','D')
        add('D',lambda:f('released_D') and both() and (n=='Switch' or s['D'][2]>0 and abs(s['D'][1])<abs(s['C'][1])))
        if n=='Switch':
            def trade():
                return pref(5,'D','C') and pref(6,'C','D')
            add(5,lambda:f('released_D') and trade(),'counter')
            add('C',lambda:f('released_D') and sorted_pair() and not both() and not trade() and inside(6,'D'))
        else:
            add('F',lambda:age<=1500 and f('released_F') and sorted_pair() and not both() and abs(s['F'][1])<abs(s['E'][1]))
    elif n=='Leak':
        add('H',lambda:jump(11,'J'))
        add('J',lambda:f('released_J') and m[10][2]>=1 and s['H'][2]>=1 and
            abs(m[10][1]-s['H'][1])<=3 and abs(m[10][0]-s['H'][0])<=6 and m[11][2]>=1 and not jump(11,'J'))
    elif n=='Divide':
        add(8,lambda:inside(3,'A'))
        add(12,lambda:out(m[4])>=1 and f('seal_B'))
    elif n=='Wheel':
        def high():
            return m[8][0]>=5 and m[8][0]-s['F'][0]>=.5 and abs(m[8][1]-f(('catch','F'))[1])<=3
        add('G',high)
        add('F',lambda:pref(8,'G','F') and out(s['G'])<0 and s['F'][2]>=max(1,abs(s['F'][3])) and not high())
    elif n=='Wedge':
        add(5,lambda:out(m[3])>=1)
        add(7,lambda:dot(1,'R')>=1.5)
    elif n=='Sweep':
        add('give',lambda:not kept and m[8][1]>=1 and f(('path',8))>0 and commit(9)
            and f(('path',9))>0 and give())
        add(5,lambda:True)
        add('E',lambda:kept and s['E'][0]>=7,'counter')
    elif n=='Seam':
        def turns():
            ids={i for i in (5,7,10,11) if i in m and m[i][2]>=1}
            if len(ids)>=2 and ids & {5,7}:
                return True
            if any(i not in m for i in (5,7,10,11)):
                raise KeyError('clear marks')
            return False
        add('E',lambda:not kept and jump(6,'D'))
        add('D',lambda:not kept and trail(6,'D') and turns() and not jump(6,'D'))
        add(5,lambda:not kept,'counter')
    elif n=='Mirror':
        add('H',lambda:inside(10,'H'))
        add('B',lambda:outside(10,'H') and f('switch_due'))
    elif n=='Sail':
        def down():
            return m[6][2]<=-1 and m[6][0]+m[6][2]*step/1000<8
        add('C',lambda:m[6][0]>=8 and not down())
        add('D',lambda:down() and s['D'][0]>=9 and f(('catch','D'))[0]-f('six_at_D')>=2)
        add('E',lambda:True)
    elif n=='Glance':
        add('give',lambda:not kept and commit(9) and give())
        add(5,lambda:not kept)
        add('J',lambda:kept and age<=1500 and out(s['J'])<=-1 and outside(11,'J'))
    elif n=='Screen':
        def press():
            return dot(8,'F')>=1.5 and f(('contest',8,'F'))
        add(14,press)
        add('F',lambda:s['E'][0]>=-.5 and s['E'][2]>=1 and m[8][2]>=1 and not press())
    elif n=='Power':
        add(18,lambda:out(m[4])<=-1)
        add(20,lambda:out(m[6])>=1 and f('outside_D'))
        add('G',lambda:s['G'][1]-s['R'][1]>=1 and s['R'][0]-s['G'][0]>=1,'counter')
    elif n=='Boot':
        add('give',lambda:not kept and (s['R'][3]>0 or f('rollout')) and m[2][3]>=1 and
            not (dot(3,'A')>=1.5 and dot(9,'A')>=1.5 and f(('path',3))<=0 and f(('path',9))<=0) and give())
        add(14,lambda:not kept)
        add('C',lambda:kept and jump(4,'B'),'counter')
        add('B',lambda:kept and not jump(4,'B'))
    elif n=='Channel':
        def closes():
            x,y,v,w=m[6]
            d=hypot(4-x,19-y)
            return not d or (v*(4-x)+w*(19-y))/d>=1.5 or f('occupies')
        add('E',closes)
        add(19,lambda:out(s['C'])<=-1 and out(m[5])<=-1 and abs(m[5][1]-s['C'][1])<=3 and
            out(m[6])>=1 and wins(f('race'),f('time_left')))
    elif n=='Relay':
        add('B',lambda:trail(4,'B'))
        add('A',lambda:True,'counter')
    else:
        raise ValueError(n)
    return rows
