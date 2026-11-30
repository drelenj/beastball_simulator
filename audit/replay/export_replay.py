"""Export a Neon-visualizer replay (extended frame format) from a real Native match. Claude, 30 Nov 2026.
Usage: python3 export_replay.py BOOK OUT.json [every_ms] [periods]"""
import json, sys
from collections import Counter
from native.blitz_archery import SWITCHES as ARCHER
from native.nbl_roster import load_nbl_workbook
from native.oracle.snapshot import Build
from audit.native.blitz1.trial import config, CANDIDATES

book, out = sys.argv[1], sys.argv[2]
every = int(sys.argv[3]) if len(sys.argv) > 3 else 100
periods = {int(p) for p in (sys.argv[4] if len(sys.argv) > 4 else '1').split(',')}
teams = ['Garvian Guardians', 'Ala Apex']
rosters = load_nbl_workbook(book, teams, technical='explicit')
cfg = config(rosters, [*ARCHER, CANDIDATES['C4'], CANDIDATES['C5']])
driver = Build(1, cfg, rosters).create(record=False)
driver.enable_stats()
m = driver.port.m
frames, nxt = [], [0]
names = {}
for t in 'AB':
    for p in getattr(rosters[t], 'players', ()):
        pid = getattr(p, 'id', None)
        if pid: names[pid] = getattr(p, 'name', pid)
orig = m.record

def record():
    orig()
    s = m.s
    if s.period not in periods or s.now < nxt[0]:
        return
    nxt[0] = s.now + every
    b = s.ball
    pl = {}
    for p in s.players.values():
        if not p.active:
            continue
        pl[p.id] = dict(x=round(p.x, 2), y=round(p.y, 2), z=round(getattr(p, 'z', 0.), 2),
                        vx=round(p.vx, 2), vy=round(p.vy, 2), role=p.role, frozen=bool(p.frozen(s.now)),
                        fatigue=round(p.fatigue, 3), carrier=b.carrier == p.id,
                        height=round(p.a.height, 2), mass=round(getattr(p.a, 'mass', 200.), 1))
    arrows = [dict(x=round(a.x, 2), y=round(a.y, 2), z=round(a.z, 2)) for a in getattr(s, 'arrows', ()) if a.live]
    frames.append(dict(t_ms=s.now, period=s.period, g_ms=s.game_ms, p_ms=s.possession_ms, owner=s.owner,
                       phase=s.phase.value, scoreA=s.score['A'], scoreB=s.score['B'],
                       ball=[round(b.x, 2), round(b.y, 2), round(b.z, 2)], carrier=b.carrier, arrows=arrows, players=pl))

m.record = record
driver.play(None)
result = driver.result()
KEEP = ('goal', 'score', 'freeze', 'arrow_release', 'save', 'interception', 'takedown', 'tackle_count', 'turnover',
        'possession_change', 'period_end', 'carry_outcome', 'stretch_goal', 'shot', 'release')
lo, hi = (frames[0]['t_ms'], frames[-1]['t_ms']) if frames else (0, 0)
events = [dict(t_ms=r['t_ms'], event=r['event'], data={k: v for k, v in (r.get('data') or {}).items()
          if isinstance(v, (str, int, float, bool)) or v is None})
          for r in m.e.log if lo <= r.get('t_ms', -1) <= hi and r['event'] in KEEP]
counts = Counter(r['event'] for r in m.e.log)
json.dump(dict(teams={'A': teams[0], 'B': teams[1]}, trace=frames, events=events, names=names,
               source=dict(config_digest=result['config_digest'], trace_hash=result['trace_hash'],
                           score=result['score'], every_ms=every, periods=sorted(periods))),
          open(out, 'w'), separators=(',', ':'))
print('frames', len(frames), 'events', len(events), 'final', result['score'], result['trace_hash'][:12])
print(counts.most_common(40))
