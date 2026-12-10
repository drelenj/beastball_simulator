import sys, json, math
root, cfg, ta, tb, seed, steps, out = sys.argv[1:8]
sys.path.insert(0, root)
from native.run import MatchDriver
from audit.native.soak import run as R
rows = []; st = dict(n=0)
oa = MatchDriver.advance
def sign_of(s, team):
    k = [p for p in s.players.values() if p.team == team and p.role == 'keeper' and p.active]
    return 1. if (k[0].x if k else 0.) < 50. else -1.
def advance(self, *a, **k):
    r = oa(self, *a, **k); e = self.port.m.e; s = e.s
    for row in e.log[st['n']:]:
        if row['event'] != 'handoff_start': continue
        d = row['data']; g, rc = s.players.get(d.get('giver')), s.players.get(d.get('receiver'))
        if not g or not rc: continue
        sg = sign_of(s, g.team)
        opps = [p for p in s.players.values() if p.team != g.team and p.role == 'field' and p.active]
        near = min((math.hypot(o.x - g.x, o.y - g.y) for o in opps), default=99.)
        rel = (rc.vx - g.vx, rc.vy - g.vy)
        rows.append(dict(rspeed=math.hypot(rc.vx, rc.vy), rfwd=rc.vx * sg, gspeed=math.hypot(g.vx, g.vy),
                         relspeed=math.hypot(*rel), gap=math.hypot(rc.x - g.x, rc.y - g.y), near=near,
                         rtop=rc.a.maximum_speed if hasattr(rc, 'a') else None))
    st['n'] = len(e.log); return r
MatchDriver.advance = advance
op = MatchDriver.play
MatchDriver.play = lambda self, max_steps=None, progress=None: op(self, int(steps))
try: R.play(cfg, [ta, tb], int(seed))
except Exception as ex: print('stopped', type(ex).__name__, ex)
json.dump(rows, open(out, 'w')); print(len(rows), 'handoffs')
