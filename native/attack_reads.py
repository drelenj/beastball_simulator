"""V2.2 cue corrections. All coordinates are perceived and already mirrored.

Return None to leave the entire PC6 progression intact. A number denotes
carry width. Missing observations support neither side of a comparison.
"""
from math import hypot

from .rulebook.playbook import QUICK_WINDOW_MS


def revised(name, role, seen, marks, age, step, kept, channel):
    def toward(i, k):
        if i not in marks or k not in seen:
            return False
        x,y,v,w=marks[i]
        return v*(seen[k][0]-x)+w*(seen[k][1]-y)>0

    def follows(i, k, other):
        if i not in marks or k not in seen or other not in seen:
            return False
        x,y,*_=marks[i]
        return hypot(x-seen[k][0],y-seen[k][1]) < hypot(x-seen[other][0],y-seen[other][1])

    def inside(i,k):
        return i in marks and k in seen and abs(marks[i][1])<abs(seen[k][1])

    def out(i):
        return i in marks and marks[i][1]*marks[i][3]>0

    def inward(i):
        return i in marks and marks[i][1]*marks[i][3]<0

    def deep(i):
        return i in marks and marks[i][2]>0

    def trail(i,k):
        return i in marks and k in seen and marks[i][0]<=seen[k][0]

    opts=[]
    def add(condition, action, branch='first'):
        if condition:
            opts.append((branch,action))

    if role=='B':  # Relay after secure control
        add(toward(6,'D'),'E')
        add(deep(6),'D')
    elif role=='F':  # Screen after secure control
        add(toward(7,'F') or inside(7,'F'),'S','exit')
    elif role!='R':
        return None
    elif name=='Mesh':
        trade=follows(3,'F','A') and follows(8,'A','F')
        add(not trade and trail(3,'A'),'A')
        add(not trade and 3 in marks and 'A' in seen and not trail(3,'A'),'F')
        add(trade,0,'counter')
    elif name=='Orbit':
        add(not kept and toward(8,'R'),'give')
        add(kept and toward(3,'R'),'A','counter')
        add(True,5)
    elif name=='Stick':
        if kept:
            return [('exit','S')]
        add(out(4),'B')
        add(inward(5) and 'B' in seen and (seen['B'][1]-marks[5][1])*marks[5][3]>0,'C')
        add(True,5,'counter')
    elif name=='Dagger':
        add(deep(5) and 'C' in seen and seen['C'][2]>0 and trail(6,'D') and seen['D'][0]>=11,'D')
        add(inside(6,'D'),'B','counter')
        add(inside(6,'D'),21,'exit')
    elif name=='Return':
        add(not kept and trail(4,'B') and toward(8,'R'),'give')
        add(not kept,5)
        add(kept and toward(11,'J'),'H','counter')
        add(kept and 'J' in seen and seen['J'][2]<0 and not toward(11,'J'),'J')
    elif name=='Switch':
        both=follows(5,'C','D') and follows(6,'C','D')
        trade=follows(5,'D','C') and follows(6,'C','D')
        add(both,'D')
        add(not both and not trade and inside(6,'D'),'C')
        add(trade,5,'counter')
    elif name=='Leak':
        add(deep(10) and toward(10,'H') and deep(11) and age>=step,'J')
        add(toward(11,'J'),'H')
        add(True,15,'exit')
    elif name=='Wheel':
        add(follows(8,'G','F'),'F')
        add(deep(8),'G')
        add(True,5,'counter')
    elif name=='Sweep':
        add(not kept and 8 in marks and marks[8][1]>0 and toward(9,'R'),'give')
        # E is the outlet if the keep lane is closed, irrespective of 3.
        add(True,5)
        add(kept,'E','counter')
    elif name=='Seam':
        if kept:
            return [('exit','G')]
        # C, E, H and J are the four vertical clears, not F.
        add(trail(6,'D') and any(deep(i) for i in (5,7,10,11)),'D')
        add(toward(6,'D'),'E')
        add(True,5,'counter')
    elif name=='Mirror':
        add(inside(10,'H'),'H')
        add(10 in marks and 'H' in seen and not inside(10,'H') and age>=step,'B')
        add(age>=step,5,'exit')
    elif name=='Glance':
        add(not kept and toward(9,'R'),'give')
        add(kept and 11 in marks and 'J' in seen and not inside(11,'J'),'J')
        add(True,5,'counter' if kept else 'first')
    elif name=='Scissors':
        both=follows(5,'C','D') and follows(6,'C','D')
        add(age>=step and both,'D')
        add(step<=age<=QUICK_WINDOW_MS and not both,'F')
        add(age>=step,20,'exit')
    elif name=='Screen':
        add(deep(8) and 'E' in seen and seen['E'][2]>0,'F')
        add(toward(8,'F'),14)
    elif name=='Power':
        add(inward(4),18)
        add(out(6),20)
        add('G' in seen and seen['G'][1]>=seen['R'][1],'G','counter')
    elif name=='Channel':
        add(channel and inward(5) and out(6),19)
        add(6 in marks and marks[6][2]<0,'E')
        add(not channel,'B','exit')
    elif name=='Boot':
        converge=toward(3,'A') and toward(9,'A')
        add(not kept and not converge and 2 in marks and marks[2][3]>0,'give')
        add(kept and toward(4,'B'),'C','counter')
        add(kept and not toward(4,'B'),'B')
        add(not kept,14)
    else:
        return None
    return opts
