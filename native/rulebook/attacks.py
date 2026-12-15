"""Field Manual 2.2 (teal halves only). Jobs are opportunities for PRISM.

Coordinates here are (depth beyond scrimmage, lateral metres toward strength).
A positive width always means the same side as A. No job writes a motor target.
"""
from dataclasses import dataclass
from .book22 import SHEETS, LETTERS
from .playbook import DURATION_MS, QUICK_WINDOW_MS


@dataclass(frozen=True)
class Card:
    page: int
    form: str
    risk: str
    protect: str
    clear: str
    widen: str
    adaptation: str
    motion: bool = False
    owner_manual: bool = True


CARDS = {
    'Mesh': Card(10,'45 Bunch','F','BCDGH','EJ','','Opposite inside rails end the cross.'),
    'Orbit': Card(11,'45 Bunch','F','BCD','','HJ','A releases on the keep.',True),
    'Stick': Card(13,'45 Spread','B','AFG','DE','','C continues to the outside rail.'),
    'Dagger': Card(14,'45 Spread','D','AFG','CHJ','','B curls on the first break.'),
    'Flood': Card(16,'45 Trips','D','ABFGH','','','S can return toward J after control.'),
    'Return': Card(17,'45 Trips','B','ACDE','','','Screeners use legal inside seals.',True),
    'Switch': Card(19,'45 Stack','D','ABFG','E','','One personal redecision delays D.'),
    'Leak': Card(20,'45 Stack','J','ABEFG','H','','J waits one personal redecision.'),
    'Divide': Card(22,'45 Split','A','','','DEHJ','Fold follows perceived R until retreat.'),
    'Wheel': Card(23,'45 Split','F','ABCDE','J','H','Two running landmarks approximate the curve.'),
    'Wedge': Card(25,'36 Bunch','B','HJ','','EF','Double releases after D feels the seal.'),
    'Sweep': Card(26,'36 Bunch','F','AB','CD','','E returns on a keep.',True),
    'Seam': Card(28,'36 Spread','D','AB','CEHJ','','G presents after protecting.'),
    'Mirror': Card(29,'36 Spread','A','AG','CJ','DEF','Second scan waits one personal redecision.'),
    'Sail': Card(31,'36 Trips','C','ABGH','','','C stays on its inside rail.'),
    'Glance': Card(32,'36 Trips','J','ACDEF','','','Glance follows a declined mesh.',True),
    'Scissors': Card(34,'36 Stack','F','ABG','HJ','','D and F wait their own redecision.'),
    'Screen': Card(35,'36 Stack','F','ABG','C','HJ','Support fires on perceived F control.'),
    'Power': Card(37,'36 Split','D','','','EFHJ','D delays one personal redecision.'),
    'Boot': Card(38,'36 Split','B','DEF','','HJ','Strong rollout separates from weak motion.',True),
    'Channel': Card(40,'36 Twin','E','','','EF','Race to y69 uses believed defender travel.'),
    'Relay': Card(41,'36 Twin','B','GH','F','','Second decision only on secure B control.'),
}
# Explicit chains are exceptions to the ordinary first-release stop.
LINKS = {'Flood':'S','Sail':'S','Screen':'F','Relay':'B'}


class Script:
    def __init__(self, row, line, sign, flank):
        self.name = row['offence'][1]
        self.card = CARDS[self.name]
        self.roles = row['labels']['attack']
        self.marks = tuple(row['labels']['defence'][str(i)] for i in range(1,12))
        self.line,self.sign,self.side = line,sign,flank
        self.log = row['attack_card'] = dict(name=row['offence_name'],page=self.card.page,
            decisions=[],frozen_skips=[],end=None,branch=None)
        self.snap = None
        self.release = None
        self.stage = 'snap'
        self.waiting = None
        self.kept = False
        self.double = set()
        self.fold_cancelled = False
        self.broken = set()

    def stop(self, play, engine, reason):
        if not self.log['end']:
            self.log['end'] = reason
            play.end(engine,reason,play.rails)
            play.attack_ended = True
            play.jet = None

    def update(self, play, engine, events):
        s = engine.s
        for event in events:
            k,d = event['event'],event['data']
            if k=='control':
                pid=d['player']
                if pid not in self.roles.values():
                    return self.stop(play,engine,'loss')
                if self.waiting:
                    if pid!=self.roles[self.waiting]:
                        return self.stop(play,engine,'other_catch')
                    self.stage,self.waiting = self.waiting,None
                elif self.stage=='snap' and pid==play.receiver:
                    self.stage='R'
                else:
                    return self.stop(play,engine,'other_control')
                engine.rb_port.reflex_pending[pid]=(event['t_ms']-1,'jet_snap_secure')
            elif k=='block_engaged':
                self.double.add(d['blocker'])
            elif k=='release' and d.get('kind') in ('pass','shot'):
                link = LINKS.get(self.name)
                if (link and d.get('kind')=='pass' and self.stage=='R'
                        and d.get('target')==self.roles[link]):
                    self.waiting=link
                else:
                    return self.stop(play,engine,'release')
            elif k in ('handoff_start','handoff_fumble','planned_rejected'):
                return self.stop(play,engine,k)
            elif k=='restart_awarded':
                return self.stop(play,engine,'dead_ball')
        if s.phase.value!='live':
            return self.stop(play,engine,'dead_ball')
        if engine.possession.pp not in (None,play.attack):
            return self.stop(play,engine,'loss')
        if s.ball.mode.value=='loose':
            return self.stop(play,engine,'loose')
        if self.snap is not None and s.now-self.snap>=DURATION_MS:
            return self.stop(play,engine,'timeout')

    def decision(self, event):
        self.log['decisions'].append(event)
        if hasattr(self,'history'):
            self.history[event['role']] = (event['spent'] or event['choice']=='play:CARD:scan',
                                           event['weak_ms'],event['switch_ms'],event['released'],event['broken'])
        self.log['branch'] = event['branch']
        for role in event['frozen']:
            if role not in self.log['frozen_skips']:
                self.log['frozen_skips'].append(role)
        if event.get('mesh') or (getattr(self,'recycle',False) and event['choice']=='play:CARD:5'
                                 and event['branch']=='counter'):
            self.kept = True

    def point(self, depth, width):
        return (min(99.,max(1.,self.line+self.sign*depth)),
                min(95.,max(5.,50+self.side*width)))

    def job(self, play, view, belief, now, step):
        if self.snap is None or self.log['end'] or now-self.snap>=DURATION_MS:
            return None
        age = now-self.snap
        role = next(k for k,v in self.roles.items() if v==view.athlete)
        if view.holds_ball:
            if role not in ('R',LINKS.get(self.name)):
                return None
            runner = play.jet if role=='R' and not self.kept else None
            return 'ATTACK',runner,(self.name,role,self.line,self.side,age,step,
                                    tuple(self.roles.items()),self.marks,self.kept)+getattr(self,"history",{}).get(role,())
        if self.waiting==role:
            return None   # receive through the live ball menu
        if role=='R' and self.stage=='snap':
            return 'JET_RECEIVE',None,play.receiver_spot
        if role=='R' and self.stage=='R' and not self.waiting:
            return None
        if play.jet==view.athlete and not self.kept:
            return 'JET_CROSS',None,play.cross_aim()
        tracks={t.entity:t for t in belief.tracks}
        r=tracks.get(play.receiver)
        rx=self.sign*(r.x-self.line) if r else self.sign*(play.receiver_spot[0]-self.line)
        ry=self.side*(r.y-50) if r else 0.
        x=self.sign*(view.x-self.line)
        y=self.side*(view.y-50)
        def route(depth,width):
            return 'QUICK_ROUTE',None,self.point(depth,width)
        if role=='R':
            return route(-2,0)
        if role=='S':
            # Keep the return inside, shaded toward the called weak outlet.
            return route(rx-2,-5 if self.name in ('Flood','Sail') else 0)
        # Delays start at permission to run, even on a long snap.
        if hasattr(self,'delays'):
            step=self.delays.get(view.athlete,step)
        return self.wing(role,x,y,max(0,now-(self.release or now)),step,rx,ry,
                         play.receiver_spot,view.signals.direct_holder)

    def wing(self,k,x,y,age,step,rx,ry,receiver,holder):
        card,n = self.card,self.name
        w = SHEETS[card.form].rails[LETTERS.index(k)]-50
        home = self.sign*(receiver[0]-self.line)
        def route(depth,width=w):
            return 'QUICK_ROUTE',None,self.point(depth,width)
        def lane(width, job='LEAD'):
            return 'LANE_'+job,None,(self.line,self.point(0,width)[1],self.sign,self.side)
        def cut(depth,width):
            if x>=depth:
                self.broken.add(k)
            return route(depth,width) if k in self.broken else route(100,w)
        def block():
            return 'BLOCK',self.roles['R'] if self.stage=='snap' else None,receiver
        if k in card.protect:
            return block()
        if k in card.clear:
            return route(100)
        if k in card.widen:
            return route(4,w+(5 if w>0 else -5))
        if card.motion and k==SHEETS[card.form].runner:
            return None
        if n=='Mesh':
            return route(3,-5) if k=='A' else route(6,5)
        if n=='Orbit':
            if k=='A':
                return route(3) if self.kept else block()
            return lane(-5 if k=='F' else -7)
        if n=='Stick':
            return route(5) if k=='B' else route(2,40) if k=='C' else route(0)
        if n=='Dagger':
            if k=='D':
                return cut(11,13)
            if k=='B':
                if x>=4:
                    self.broken.add(k)
                return route(2,10) if k in self.broken else route(5)
            return route(0)
        if n=='Flood':
            return route(*{'C':(12,28),'D':(7,35),'E':(2,42),'J':(0,w)}[k])
        if n=='Return':
            if k in 'FG':
                return lane(-5,'SEAL_IN')
            if k=='H':
                return route(3,-20)
            if x>=11:
                self.broken.add(k)
            return route(4 if k in self.broken else 12)
        if n in ('Switch','Leak','Scissors'):
            if (n,k) in (('Switch','D'),('Leak','J'),('Scissors','D'),('Scissors','F')) and age<step:
                return route(x if hasattr(self,"delays") else -4)
            if n=='Switch':
                return route(*{'C':(4,38),'D':(12,22),'H':(4,-38),'J':(9,-43)}[k])
            if n=='Leak':
                return cut(3,-12) if k=='J' else route(7,w+5)
            return route(*{'C':(7,30),'D':(7,20),'E':(11,43),'F':(11,32)}[k])
        if n in ('Divide','Power'):
            if k in 'BC':
                return lane(8,'SEAL_IN')
            if k=='A':
                return lane(8 if n=='Divide' else 18)
            if k=='D':
                return route(-1) if age<step else lane(27)
            if n=='Divide' and k=='G':
                return route(rx-2,-15)
            if holder!=self.roles['R']:
                return route(-4)
            if n=='Divide' and rx<home:
                self.fold_cancelled=True
            if self.fold_cancelled:
                return block()
            if x>rx-2 and y<ry:
                return route(rx-3,w)
            if n=='Divide' and y>=ry:
                return lane(5,'SEAL_OUT')
            return route(rx-2,ry+5)
        if n=='Wheel':
            if k=='G':
                return cut(5,-5)
            if y<=-18:
                self.broken.add(k)
            return route(12,-20) if k in self.broken else route(0,-20)
        if n=='Wedge':
            if k in 'AB':
                return lane(5 if k=='A' else 7)
            if k in 'CD':
                if k=='D' and self.roles[k] in self.double:
                    return route(4)
                return lane(6,'DOUBLE')
            return route(2,-10) if holder==self.roles['R'] else block()
        if n=='Sweep':
            if k in 'GH':
                return lane(-5 if k=='G' else -8)
            if k=='J':
                return route(0)
            if self.kept and x>=7:
                self.broken.add(k)
            return route(4) if k in self.broken else route(12)
        if n=='Seam':
            if k=='D':
                return route(4,-5)
            if k=='G':
                return block() if age<step else route(rx-2,-5)
            return route(0)
        if n=='Mirror':
            return route(4,w+(6 if w>0 else -6))
        if n=='Sail':
            return route(*{'F':(2,43),'E':(7,37),'D':(12,31),'C':(4,21),'J':(0,w)}[k])
        if n=='Glance':
            return lane(-5) if k=='G' else route(12,-5) if k=='H' else cut(5,-5)
        if n=='Screen':
            if k=='F':
                return route(-1)
            return lane(27,'SEAL_IN') if holder==self.roles['F'] else route(2,w+3)
        if n=='Boot':
            return lane(-6) if k=='G' else route(2,20) if k=='B' else route(9,20)
        if n=='Channel':
            if k=='J':
                return route(0)
            if k in 'CD' and age>=step:
                return lane(19,'SEAL_IN' if k=='C' else 'SEAL_OUT')
            if k in 'GH':
                return route(rx-2,w)
            return route(3,w-5 if k in 'ABC' else w+5)
        if n=='Relay':
            return route(*{'A':(-1,5),'B':(3,11),'C':(4,5),'D':(6,11),'E':(4,31),'J':(0,w)}[k])
        raise ValueError((n,k))
