"""Questions on underspecified cues, without choosing thresholds from results."""
from math import dist
import gzip
import json
from .diagnose import ROOT,CARDS,q,table

# Measure on perceptions because any future rule would use those inputs.
QUESTIONS={
'Mesh':('What depth difference separates trailing and sitting?', '3-A x'),
'Orbit':('What rate of closing on R counts, and does it override widening?', '8-R toward','8 out'),
'Stick':('How much movement is widening or narrowing toward B?', '4 out','5-B lateral'),
'Dagger':('How close must 5 stay to C? How much trail for the dig?', '5-C distance','6-D x','D x'),
'Flood':('What is low versus retreating, and how clear must C be?', '6 x','6 vx','5-C x'),
'Return':('What trail, close and jump justify the two exchanges?', '4-B x','8-R toward','11-J toward'),
'Switch':('How much closer to C than D counts as following C?', '5-CD follow','6-CD follow','6-D inside'),
'Leak':('What counts as following H or jumping J? How long is a step?', '10-H toward','11-J toward','step ms'),
'Divide':('What is inside A? When is the bend open?', '3-A inside','4 out'),
'Wheel':('When is 8 high and when should F be led upfield?', '8-GF follow','8 x','F y','F vx'),
'Wedge':('What outward speed or closing speed counts? When do both leads lose?', '3 out','1 vx','A x','B x'),
'Sweep':('What position is late across and what constitutes taking R?', '8 y','9-R toward','9 out'),
'Seam':('Which clearing markers and how many must turn?', 'deep count','6-D x','6-D toward'),
'Mirror':('Does squeezing mean leverage or motion? How long does the switch take?', '10-H inside','10 out','step ms'),
'Sail':('Is deep a location or retreat? What spacing makes D safe?', '6 x','6 vx','6-D distance'),
'Glance':('What constitutes commitment, and how long may R look for J?', '9-R toward','11-J inside','age ms'),
'Scissors':('How long are the independent delays and what constitutes late?', 'step ms','age ms','5-CD follow','6-CD follow'),
'Screen':('How much of E’s step must precede the throw? When has 7 cut off F?', 'E vx','8 vx','7-F toward'),
'Power':('How much inward movement and how far across R must G travel?', '4 out','6 out','G-R y'),
'Boot':('What movement counts as a strong follow or two converging defenders?', '2 vy','3-A toward','9-A toward','4-B toward'),
'Channel':('What is following inside and when is the gap too late?', '5 out','6 out','5-C inside','race won'),
'Relay':('How much trail and what movement counts as jumping D after the catch?', '4-B x','6-D toward:B','6 vx:B'),
}


def measure(row,key):
    key,_,who=key.partition(':')
    if row['role']!=(who or 'R'):
        return None
    m=row['marks']
    s=row['seen']
    if key in ('age ms','step ms'):
        return row[key.split()[0]]
    if key=='deep count':
        return sum(i in m and m[i][2]>0 for i in ('5','7','10','11'))
    if key=='race won':
        return float(row['can_run'])
    pair,op=key.split()
    i,_,other=pair.partition('-')
    a=(m if i.isdigit() else s).get(i)
    if a is None or any(k not in s for k in other):
        return None
    b=s[other[0]] if other else (0,0,0,0)
    if op in ('x','y','vx','vy'):
        j=('x','y','vx','vy').index(op)
        return a[j]-b[j]
    if op=='out':
        return a[3]*(1 if a[1]>0 else -1 if a[1]<0 else 0)
    if op=='inside':
        return abs(b[1])-abs(a[1])
    d=dist(a[:2],b[:2])
    if op=='distance':
        return d
    if op=='follow':
        return dist(a[:2],s[other[1]][:2])-d
    if op=='lateral':
        return a[3]*(1 if b[1]>a[1] else -1 if b[1]<a[1] else 0)
    assert op=='toward'
    return ((b[0]-a[0])*a[2]+(b[1]-a[1])*a[3])/d if d else None


def main():
    data=json.load(gzip.open(ROOT/'decisions.json.gz'))
    print('# Questions for the playbook designer\n')
    print('These are distributions of the original PC6 input beliefs, not fitted thresholds. Read n and P10 / P50 / P90 on handler R observations unless suffixed :B. Missing tracks are excluded. Depth x is positive toward the attacked goal and y positive toward strength, in metres. Velocity and projected speed are in m/s. Pair x or y subtracts the second position from the first. Positive inside means less absolute width. Positive follow means closer to the first runner than the second. Toward and lateral are velocity components toward the named player. Deep count counts perceived retreating vertical marks. Race won is binary. No B control means no B decision distribution.\n')
    rows=[]
    for name in CARDS:
        question,*keys=QUESTIONS[name]
        cells=[]
        for key in keys:
            vals=[v for r in data if r['name']==name and (v:=measure(r,key)) is not None]
            cells.append(f'{key} n={len(vals)} · {q(vals)}')
        rows.append((name,question,'<br>'.join(cells)))
    table('Card/Unspecified boundary/Decision distributions',rows)
    print('Cross-card questions include what radius defines reaching a landmark, what counts as an open lead and how long to wait for an unseen cue. See the per-slot closest distances and TTC minus release distributions in the decision audit. No such thresholds were fitted in PC7.')


if __name__=='__main__':
    main()
