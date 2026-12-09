"""Measure passing purpose in full Native games (true-state analysis, not cognition).
usage: python3 purpose.py ENGINE_ROOT CONFIG 'TEAM A' 'TEAM B' SEED OUT.json
Records, at every pass release and handoff: carrier's open run ahead, nearest defender, hold time since gaining the ball,
receiver gain, teammates reachable through an open lane, and the possession's eventual points. Also every control /
release / handoff / tackle moment for an empirical value-of-possession table."""
import sys, json, math
root, cfg, ta, tb, seed, out = sys.argv[1:7]
sys.path.insert(0, root)
from native.run import MatchDriver
from audit.native.soak import run as R

def sign_of(s, team):
    k = [p for p in s.players.values() if p.team == team and p.role == 'keeper' and p.active]
    return 1. if (k[0].x if k else 0.) < 50. else -1.

def lane_clear(ax, ay, bx, by, opps):
    dx, dy = bx - ax, by - ay; d2 = dx * dx + dy * dy or 1e-9
    best = 99.
    for o in opps:
        f = max(0., min(1., ((o.x - ax) * dx + (o.y - ay) * dy) / d2))
        best = min(best, math.hypot(o.x - ax - f * dx, o.y - ay - f * dy))
    return best

def features(s, pid, sg):
    me = s.players[pid]
    opps = [p for p in s.players.values() if p.team != me.team and p.role == 'field' and p.active]
    mates = [p for p in s.players.values() if p.team == me.team and p.role == 'field' and p.active and p.id != pid]
    near = min((math.hypot(o.x - me.x, o.y - me.y) for o in opps), default=99.)
    run = 25.
    for o in opps:
        fwd = (o.x - me.x) * sg
        if fwd > -2 and abs(o.y - me.y) < fwd * .8 + 3:
            run = min(run, max(0., math.hypot(o.x - me.x, o.y - me.y) - 3.))
    reach = [m for m in mates if 4. <= math.hypot(m.x - me.x, m.y - me.y) <= 35. and lane_clear(me.x, me.y, m.x, m.y, opps) > 2.5]
    ahead = [m for m in reach if (m.x - me.x) * sg > 3.]
    return dict(x=me.x, y=me.y, dgoal=(100. - me.x) if sg > 0 else me.x, near=near, run=run,
                reach=len(reach), reach_ahead=len(ahead))

rows, moments, passes = [], [], []
orig = MatchDriver.advance
state = dict(n=0, holder=None, since=0, tc=0)
def advance(self, *a, **k):
    r = orig(self, *a, **k)
    e = self.port.m.e; s = e.s; log = e.log
    for row in log[state['n']:]:
        ev = row['event']; d = row.get('data') or {}
        if ev == 'tackle_count':
            state['tc'] = d.get('count_to', state['tc'])
        if ev in ('possession', 'restart_release'):
            state['tc'] = 0
        if ev in ('control', 'handoff_complete') and row.get('carrier'):
            state['holder'], state['since'] = row['carrier'], row['live_ms']
        team = row.get('owner')
        if ev in ('control', 'release', 'handoff_start', 'tackle_count') and team in ('A', 'B'):
            bx = row['ball'][0]; sg = sign_of(s, team)
            moments.append(dict(t=row['live_ms'], team=team, dgoal=(100. - bx) if sg > 0 else bx, tc=state['tc'],
                                score=dict(row['score']), ev=ev))
        if (ev == 'release' and d.get('kind') == 'pass') or ev == 'handoff_start':
            pid = d.get('player') or d.get('giver')
            if pid in s.players:
                me = s.players[pid]; sg = sign_of(s, me.team)
                f = features(s, pid, sg)
                tgt = d.get('target') or d.get('receiver')
                gain = None
                if tgt in s.players:
                    gain = (s.players[tgt].x - me.x) * sg
                f.update(kind='pass' if ev == 'release' else 'handoff', t=row['live_ms'], team=me.team, tc=state['tc'],
                         hold=(row['live_ms'] - state['since']) / 1000. if state['holder'] == pid else None,
                         gain=gain, score=dict(row['score']))
                passes.append(f)
        if ev == 'possession':
            moments.append(dict(t=row['live_ms'], team='END', prev=d.get('previous'), score=dict(row['score'])))
    state['n'] = len(log)
    return r
MatchDriver.advance = advance
row = R.play(cfg, [ta, tb], int(seed))
# points of possession for each moment / pass: own score at the next possession change minus own score now
ends = [m for m in moments if m['team'] == 'END']
def pts(m):
    for e in ends:
        if e['t'] >= m['t'] and e.get('prev') == m['team']:
            return e['score'][m['team']] - m['score'][m['team']]
    return None
for m in moments:
    if m['team'] != 'END': m['pts'] = pts(m)
for p in passes: p['pts'] = pts(p)
json.dump(dict(game=[ta, tb, int(seed)], score=row['score'], status=row['status'],
               moments=[m for m in moments if m['team'] != 'END'], passes=passes), open(out, 'w'))
print('done', row['score'], len(passes), 'passes+handoffs', len(moments), 'moments')
