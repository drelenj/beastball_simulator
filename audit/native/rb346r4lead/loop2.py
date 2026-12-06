import sys,json,signal,collections
sys.path.insert(0,'/home/claude/wt346')
from audit.native.soak import run as R
from native.run import MatchDriver
import native.run as NR
cap={}
orig=MatchDriver.play
def play(self,max_steps=None,progress=None):
    cap['d']=self
    def alarm(*a): raise TimeoutError
    signal.signal(signal.SIGALRM,alarm)
    while not self.final:
        signal.alarm(20)
        try: self.advance()
        except TimeoutError:
            e=self.port.m.e; log=e.log
            print('STUCK at step',self.steps,'now',e.s.now,'log',len(log))
            c=collections.Counter((r['event'],r.get('player') or r['data'].get('player')) for r in log[-3000:])
            print(c.most_common(12))
            for r in log[-3000:-2980]: print(json.dumps({k:r[k] for k in ('event','t_ms','live_ms') if k in r}), json.dumps(r['data'],default=str)[:300])
            b=e.s.ball; print('ball',b.x,b.y,b.z,b.vx,b.vy,b.vz,b.carrier,getattr(b,'mode',None),e.s.phase)
            first=None
            for r in log[len(log)-60000 if len(log)>60000 else 0:]:
                pass
            raise SystemExit
        signal.alarm(0)
MatchDriver.play=play
R.play('FINAL2_K10_CL',[sys.argv[1],sys.argv[2]],int(sys.argv[3]))
