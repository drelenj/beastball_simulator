"""Why run-by runs end: state of the ball and the carrier's last events when each run closes (RB-3.48a)."""
import sys, json, collections
root, steps, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sys.path.insert(0, root)
from native.rulebook import run_by as RBL
from native.run import MatchDriver
from audit.native.soak import run as R
ctx = {}; rows = []
oobs, oclose = RBL.RunByLog.observe, RBL.RunByLog.close
def observe(self, state, events):
    ctx['state'], ctx['events'] = state, events
    return oobs(self, state, events)
def close(self, athlete, now, reason):
    run = self.active.get(athlete)
    if run is not None:
        s = ctx.get('state'); ev = ctx.get('events') or []
        c = run['carrier']
        mine = [e['event'] for e in ev if c in json.dumps(e.get('data', {}), default=str)]
        rows.append(dict(reason=reason, dur=now-run['start_ms'], dist=run['closest']['distance_m'],
                         new_carrier=(s.ball.carrier if s else None),
                         new_is_runner=(s.ball.carrier == athlete) if s else None,
                         phase=(s.phase.value if s else None), carrier_events=mine[:6]))
    return oclose(self, athlete, now, reason)
RBL.RunByLog.observe, RBL.RunByLog.close = observe, close
op = MatchDriver.play
MatchDriver.play = lambda self, max_steps=None, progress=None: op(self, steps)
try: R.play('FINAL3_K10_RH', ['Garvian Guardians', 'Ala Apex'], 1)
except Exception as e: print('stopped', type(e).__name__, e)
json.dump(rows, open(out, 'w'))
print('closed runs', len(rows))
for reason in sorted({r['reason'] for r in rows}):
    sub = [r for r in rows if r['reason'] == reason]
    print(reason, len(sub), collections.Counter(r['phase'] for r in sub).most_common(3),
          'ball now with nobody', sum(r['new_carrier'] is None for r in sub),
          'with runner', sum(bool(r['new_is_runner']) for r in sub))
    print('   carrier events', collections.Counter(e for r in sub for e in r['carrier_events']).most_common(8))
