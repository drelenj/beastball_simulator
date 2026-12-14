"""Manual practice reps. Isolate coaching variations in median fixtures only.

Run as python -m audit.native.atlas50b.practice. The league runner never
imports this module. No forced completions or changes to defender choices.
"""
import json
from math import hypot
from pathlib import Path
from unittest.mock import patch

from native.rulebook.test_atlas50b import live, PC6, SET
from native.rulebook.attacks import CARDS,Script

normal = Script.wing


def alternate(self,k,x,y,age,step,rx,ry,receiver,holder):
    # Coach-controlled variations from the practice prompts. Alter only the
    # designated job, leaving the remaining roles and read logic alone.
    if self.name=='Mesh' and k=='F':
        return 'QUICK_ROUTE',None,self.point(5,5)
    if (self.name,k) in [('Switch','D'),('Leak','J'),('Scissors','F')]:
        step*=2
    if self.name=='Sail' and k=='C':
        return None
    if self.name=='Screen' and k in 'DE' and holder==self.roles['F']:
        # Late support control rep. Never authorize early contact.
        return None
    return normal(self,k,x,y,age,step,rx,ry,receiver,holder)


def rep(name,mirror,control):
    c=CARDS[name]
    d=live.restart(c.form,name,mirror,SET,'MAN' if control!='free' else 'FREE')
    p=d.port
    row=p.atlas.pending
    play=p.active_play
    state=p.m.s
    slots={pid:k for k,pid in row['labels']['attack'].items()}
    cue=row['attack_card']
    cursor=len(p.m.e.log)
    events=[]
    closest={}
    deadline=None
    for _ in range(500):
        d.advance()
        now=state.now
        snap=play.script.snap
        if snap is None:
            continue
        for e in p.m.e.log[cursor:]:
            kind,data=e['event'],e['data']
            if kind=='control':
                who=data['player']
                a=state.players[who]
                gap=min(hypot(a.x-b.x,a.y-b.y) for b in state.players.values()
                        if b.active and b.team!=a.team)
                events.append([e['t_ms']-snap,kind,slots.get(who,who),round(gap,3),round(hypot(a.vx,a.vy),3)])
            elif kind in ('release','handoff_start','handoff_complete','handoff_fumble','tackle_count'):
                events.append([e['t_ms']-snap,kind,slots.get(data.get('target'))])
            assert kind!='snap_violation'
        cursor=len(p.m.e.log)
        for pair in {'Mesh':['AF'],'Switch':['CD'],'Scissors':['CD','EF'],'Power':['AD']}.get(name,[]):
            a,b=[state.players[row['labels']['attack'][k]] for k in pair]
            closest[pair]=min(closest.get(pair,100),round(hypot(a.x-b.x,a.y-b.y),3))
        if cue['end'] and deadline is None:
            deadline=now+1500
        if p.active_play is not play or state.phase.value!='live' or deadline and now>=deadline:
            break
    assert not row['fallbacks'] and cue['end']
    return dict(page=c.page,card=name,mirror=mirror,fixture=control,events=events,
                minimum_separation_m=closest,script=cue)


def main():
    rows=[]
    with patch.object(live,'PC3',PC6):
        for name in CARDS:
            for mirror in 'NM':
                rows.extend(rep(name,mirror,k) for k in ('man','free'))
                if name in ('Mesh','Switch','Leak','Scissors','Sail','Screen'):
                    with patch.object(Script,'wing',alternate):
                        rows.append(rep(name,mirror,'variation'))
    Path(__file__).with_name('practice.json').write_text(json.dumps(rows,sort_keys=True,indent=1)+'\n')
    print(len(rows))


if __name__=='__main__':
    main()
