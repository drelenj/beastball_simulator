"""What happens after the ball changes hands (true-state analysis, not cognition).
usage: python3 aftermath.py ENGINE_ROOT CONFIG 'TEAM A' 'TEAM B' SEED OUT.json
For every holder spell (catch of a pass, completed handoff, recovery) records: how it started, ball spot, holder speed
as share of top speed, nearest defender, forward gain until the spell ends, spell length, how it ended, and the
possession's points from the start of the spell. Also a 100 ms ball trace so read 'keep' decisions can be scored."""
import sys, json, math
root, cfg, ta, tb, seed, out = sys.argv[1:7]
sys.path.insert(0, root)
from native.run import MatchDriver
from audit.native.soak import run as R

def sign_of(s, team):
    k = [p for p in s.players.values() if p.team == team and p.role == 'keeper' and p.active]
    return 1. if (k[0].x if k else 0.) < 50. else -1.

spells, ends, trace = [], [], []
st = dict(n=0, cur=None, last_trace=-1)

def close(row, how):
    c = st['cur']
    if c is None:
        return
    s_ball = row['ball'][0] if row.get('ball') else c['x0']
    c.update(gain=(s_ball - c['x0']) * c['sg'], dur=(row['live_ms'] - c['t']) / 1000., end=how)
    spells.append(c); st['cur'] = None

orig = MatchDriver.advance
def advance(self, *a, **k):
    r = orig(self, *a, **k)
    e = self.port.m.e; s = e.s; log = e.log
    for row in log[st['n']:]:
        ev = row['event']; d = row.get('data') or {}
        if ev in ('release', 'handoff_start'):
            close(row, (d.get('kind') or 'release') if ev == 'release' else 'handoff')
        elif ev in ('possession',):
            close(row, 'possession_change')
            ends.append(dict(t=row['live_ms'], prev=d.get('previous'), score=dict(row['score'])))
        elif ev in ('c3_down', 'c3_grounding') and st['cur'] and d.get('player', d.get('carrier')) == st['cur']['holder']:
            close(row, 'downed')
        if ev in ('control', 'handoff_complete') and row.get('carrier') in s.players:
            if st['cur'] and st['cur']['holder'] != row['carrier']:
                close(row, 'lost')
            if st['cur'] is None:
                p = s.players[row['carrier']]; sg = sign_of(s, p.team)
                opps = [q for q in s.players.values() if q.team != p.team and q.role == 'field' and q.active]
                near = min((math.hypot(q.x - p.x, q.y - p.y) for q in opps), default=99.)
                st['cur'] = dict(holder=p.id, team=p.team, start='handoff' if ev == 'handoff_complete' else (d.get('how') or 'control'),
                                 giver=d.get('giver'), t=row['live_ms'], x0=row['ball'][0], sg=sg,
                                 dgoal=(100. - row['ball'][0]) if sg > 0 else row['ball'][0], near=near,
                                 speed_share=math.hypot(p.vx, p.vy) / p.a.maximum_speed,
                                 fwd_mps=p.vx * sg, score=dict(row['score']))
    if s.live_ms - st['last_trace'] >= 100:
        st['last_trace'] = s.live_ms; trace.append((s.live_ms, round(s.ball.x, 2), s.ball.carrier))
    st['n'] = len(log)
    return r
MatchDriver.advance = advance
row = R.play(cfg, [ta, tb], int(seed))

def pts(m):
    for x in ends:
        if x['t'] >= m['t'] and x['prev'] == m['team']:
            return x['score'][m['team']] - m['score'][m['team']]
    return None
for sp in spells:
    sp['pts'] = pts(sp)
json.dump(dict(game=[ta, tb, int(seed)], config=cfg, score=row['score'], spells=spells, trace=trace,
               read_handoff=row.get('read_handoff', [])), open(out, 'w'))
print('done', row['score'], len(spells), 'spells')
