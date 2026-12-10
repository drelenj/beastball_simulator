import sys, json
root, cfg, ta, tb, seed, steps, out = sys.argv[1:8]
sys.path.insert(0, root)
import native.value_carrier as VC, native.paired_policy as paired, native.cognition_rb3 as rb
import native.prism_core as PC
from native.run import MatchDriver
from audit.native.soak import run as R
from math import hypot
last = {}
orig_t = VC.CarrierValues._transfer
def _transfer(self, receiver, aim, handoff, speed, height, wait_ms, jet_toss):
    v = orig_t(self, receiver, aim, handoff, speed, height, wait_ms, jet_toss)
    if not handoff and aim is not None and self.known.get(receiver) is not None:
        view = self.view
        distance = hypot(aim[0]-self.start[0], aim[1]-self.start[1])
        sp = self.speed(receiver, distance) if speed is None else speed
        windup = self.exchange_time() if jet_toss else rb.release_time_s(view)
        margin, flight, _ = paired.arrival_clearance(view, aim, sp, height, self.opponents, wait_ms, details=True, windup_s=windup)
        if flight is not None:
            wing = rb.LANE_MARGIN_M; pi = max(0., min(1., (wing - margin) / (2*wing)))
            pc = (1-pi) * self.security(receiver, sp, VC.PASS_MISS)
            last[(view.athlete, receiver)] = dict(p_int=round(pi,3), p_comp=round(pc,3), margin=round(margin,2), dist=round(distance,1))
    return v
VC.CarrierValues._transfer = _transfer
picks = []; orig_c = PC.Menu.choose
def choose(self, name, options, *a, **k):
    sel = orig_c(self, name, options, *a, **k)
    if name == 'carrier' and sel.label.startswith('pass:'):
        tgt = sel.label.split(':', 1)[1]
        key = next((kk for kk in last if kk[1] == tgt), None)
        if key: picks.append(dict(passer=key[0], target=tgt, **last[key]))
    last.clear()
    return sel
PC.Menu.choose = choose
events = []
oa = MatchDriver.advance; st = dict(n=0)
def advance(self, *a, **k):
    r = oa(self, *a, **k); log = self.port.m.e.log
    for row in log[st['n']:]:
        if row['event'] in ('release', 'control', 'possession', 'tackle_count', 'boundary', 'goal'):
            d = row.get('data') or {}
            events.append(dict(ev=row['event'], t=row['live_ms'], carrier=row.get('carrier'), owner=row.get('owner'), kind=d.get('kind'), player=d.get('player'), target=d.get('target')))
    st['n'] = len(log); return r
MatchDriver.advance = advance
op = MatchDriver.play
MatchDriver.play = lambda self, max_steps=None, progress=None: op(self, int(steps))
try: R.play(cfg, [ta, tb], int(seed))
except Exception as e: print('stopped', type(e).__name__)
json.dump(dict(picks=picks, events=events), open(out, 'w')); print(len(picks), 'chosen passes', len(events), 'events')
