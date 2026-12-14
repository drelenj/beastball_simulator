"""Controlled card reads using the slots from actual mirrored CHECK scenes."""
from types import SimpleNamespace as NS
from pathlib import Path
import json

from native.play_options import counter_direction, levels_order
from native.rulebook import test_atlas49d as scenes
from native.rulebook.manual import assignment
from native.rulebook.playbook import GRID, SWITCH, CLOUD, ROBBER, EXCHANGE, LEVELS, COUNTER


def practice(i):
    side=(1,-1)[i]
    result={}
    for scheme,attack in [(GRID,'FLOOD'),(CLOUD,LEVELS[i]),(EXCHANGE,COUNTER[i]),
                          (SWITCH,'CROSS'),(ROBBER,'QUICK')]:
        d=scenes.restart('BUNCH',attack,'NM'[i],'SET',scheme)
        p=d.port.active_play
        c=p.card
        ids=c['roles']
        markers=c['markers']
        p.start_ms=0
        signals=NS(ball_status='held',direct_holder=ids['R'],possession_ms=30000)
        v=NS(signals=signals,attack_sign=1,own_control_ms=500,y=50+2*side,team='A',
             play_directive=('COUNTER',None,(50,side,ids['F'],ids['G'],ids['D'])),
             status_indicators=())
        b=NS(tracks=[],last_ball=None)

        def track(slot,x,dy,vy=0):
            return NS(entity=ids[slot],team='A',role='field',x=x,y=50+side*dy,vx=0,vy=side*vy)

        def job(slot,now=0):
            m=markers[ids[slot]]
            return assignment(p,m,v,b,p.directive(m),now,200,())

        if scheme==GRID:
            assert len(p.anchors)==9
            result['D2']=[job('S')[0],job('R')[0],len(p.anchors)]
        if scheme==CLOUD:
            b.tracks=[track('E',49,15)]
            before=job('E')[0],job('D')[0],job('C')[0]
            b.tracks[0].x=52
            after=job('E')[0],job('D')[0],job('C')[0]
            assert before==('COVER','COVER','CAP') and after==('MAN','COVER','CAP')
            result['D5']=[before,after]
            helper=NS(team='B',entity='helper',role='field',x=58,y=50+side*15,vx=-1)
            receivers=[track('B',54,15),track('C',59,15)]
            def choice():
                order=levels_order(v,[helper,*receivers],50,side,*[ids[k] for k in 'BCF'])
                return next(k for k in ids if ids[k]==order[0])
            step=choice()
            helper.vx=1
            sink=choice()
            receivers[1].x=54
            v.own_control_ms=1000
            result['S9']=[step,sink,choice()]
            assert result['S9']==['C','B','F']
        if scheme==EXCHANGE:
            tests=[]
            for k in ('R','E'):
                signals.direct_holder=ids[k]
                tests.append([job('R')[0],job('E')[0]])
            result['D6']=tests
            assert tests==[['MAN','LOCK'],['COVER','MAN']]
            edge=NS(team='B',role='field',x=55,y=50-side*10,vy=0)
            v.own_control_ms=0
            v.y=50
            fake=counter_direction(v,[edge])
            v.own_control_ms=800
            hold=counter_direction(v,[edge])
            edge.vy=side*2
            result['S10']=[fake,hold,counter_direction(v,[edge])]
            assert result['S10']==['show','strong','weak']
        if scheme==SWITCH:
            from native.rulebook.manual import deliver
            b.tracks=[track('A',52,3,-4),track('F',52,-3,4)]
            def marks(t):
                return [next(k for k in ids if ids[k]==job(slot,t)[1]) for slot in 'AF']
            first=marks(0)
            b.tracks[0].y=50-side*4
            deliver(c,199)
            early=marks(199)
            deliver(c,200)
            after=marks(200)
            assert first==early==['A','F'] and after==['F','A']
            result['D4']=[first,early,after]
        if scheme==ROBBER:
            b.tracks=[track('S',50,0)]
            stays=job('S')[0]
            b.tracks[0].x=52
            result['D7']=[stays,job('S')[0]]
            assert result['D7']==['READER','MAN']
    return result


if __name__=='__main__':
    scenes.PC3=(*scenes.PC3,'playbook4')
    out={m:practice(i) for i,m in enumerate('NM')}
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
