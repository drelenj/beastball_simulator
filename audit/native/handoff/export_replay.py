"""Export a Native game (or its first N steps) as a Beastball Replay Visualizer file.
usage: python3 export_replay.py ENGINE_ROOT CONFIG 'TEAM A' 'TEAM B' SEED STEPS EVERY_MS OUT.json"""
import sys, json
root, cfg, ta, tb, seed, steps, every, out = sys.argv[1:9]
clips = [int(x) for x in sys.argv[9].split(",")] if len(sys.argv) > 9 else []  # optional engine t_ms centres: one file per clip, -8 s .. +6 s
sys.path.insert(0, root)
from native.run import MatchDriver
from audit.native.soak import run as R
grab = {}
oi = MatchDriver.__init__
def init(self, *a, **k):
    oi(self, *a, **k); grab['d'] = self
    self.port.m.cfg['record_positions_every_ms'] = int(every); self.port.m.next_trace = 0
MatchDriver.__init__ = init
op = MatchDriver.play
MatchDriver.play = lambda self, max_steps=None, progress=None: op(self, int(steps))
try:
    row = R.play(cfg, [ta, tb], int(seed))
except Exception as e:
    print('stopped', type(e).__name__, e)
m = grab['d'].port.m
keep = ('handoff_start', 'handoff_complete', 'release', 'control', 'goal', 'score', 'c3_down', 'possession', 'block_engaged')
ev = [dict(t_ms=r['t_ms'], event=r['event'], data=dict(team=r.get('owner'), player=(r.get('data') or {}).get('player') or (r.get('data') or {}).get('giver')),
           label=r['event'] + (' • ' + str((r.get('data') or {}).get('giver') or (r.get('data') or {}).get('player') or '') if r.get('data') else ''))
      for r in m.e.log if r['event'] in keep]
hs = [e for e in ev if e['event'].startswith('handoff')]
ev = hs + [e for e in ev if not e['event'].startswith('handoff')]
# enrich frames: role, carrier, score, body size (viewer accepts dict-form players)
P = m.s.players
def body(p, name, default):
    v = getattr(p.a, name, None)
    return float(v) if isinstance(v, (int, float)) else default
log = m.e.log; li = 0; score = {'A': 0, 'B': 0}; carrier = None
frames = []
for f in m.trace:
    while li < len(log) and log[li]['t_ms'] <= f['t_ms']:
        r = log[li]; li += 1
        if r.get('score'): score = dict(r['score'])
        if r['event'] in ('control', 'handoff_complete') and r.get('carrier'): carrier = r['carrier']
        if r['event'] in ('release', 'possession', 'handoff_start') : carrier = None
    pl = {}
    for pid, v in f['players'].items():
        p = P.get(pid)
        pl[pid] = dict(x=v[0], y=v[1], fatigue=v[2], frozen=bool(v[3]), team=pid[0],
                       role=(p.role if p else 'field'), carrier=(pid == carrier),
                       height=body(p, 'height', 2.55) if p else 2.55, mass=body(p, 'mass', 230) if p else 230)
    frames.append(dict(f, players=pl, score=dict(score), carrier=carrier))
for c in clips:
    fr = [f for f in frames if c - 8000 <= f['t_ms'] <= c + 6000]
    evc = [e for e in ev if c - 8000 <= e['t_ms'] <= c + 6000]
    json.dump(dict(teams={'A': ta, 'B': tb}, trace=fr, events=evc), open(out.replace('.json', f'_t{c}.json'), 'w'), separators=(',', ':'))
if clips:
    raise SystemExit(f'wrote {len(clips)} clips')
json.dump(dict(teams={'A': ta, 'B': tb}, trace=frames, events=sorted(ev[:400], key=lambda e: e['t_ms'])), open(out, 'w'), separators=(',', ':'))
print('handoffs at (mm:ss of clip):', [f"{(e['t_ms']-m.trace[0]['t_ms'])//60000}:{(e['t_ms']-m.trace[0]['t_ms'])//1000%60:02d}" for e in hs if e['event']=='handoff_complete'])
print('frames', len(m.trace), 't', m.trace[0]['t_ms'], '->', m.trace[-1]['t_ms'], 'handoff events', len(hs))
