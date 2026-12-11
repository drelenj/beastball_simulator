import sys, json, collections
from math import hypot
root, steps = sys.argv[1], int(sys.argv[2])
sys.path.insert(0, root)
import native.read_handoff as RH
from native.run import MatchDriver
from audit.native.soak import run as R
reasons = collections.Counter(); samples = []
orig = RH.eligible_reads
def eligible_reads(view, tracks, keep_aim):
    out = orig(view, tracks, keep_aim)
    try:
        carrier = RH.own_track(view); seconds = RH.exchange_seconds(view)
        own_spot = (view.x + view.body.vx*seconds, view.y + view.body.vy*seconds)
        for r in tracks:
            if r.team != view.team or r.entity == view.athlete or r.role != 'field': continue
            if hypot(r.x-view.x, r.y-view.y) > 8: continue
            top = RH.top_speed(view, r); speed, past = RH.stride(r.vx, r.vy, carrier.vx, carrier.vy)
            spot = RH.projected(r, view, seconds); reach, height = RH.body_sizes(view, r.entity)
            gap_end = hypot(spot[0]-own_spot[0], spot[1]-own_spot[1])
            gmin = min(hypot(RH.projected(r, view, t*seconds/10)[0]-(view.x+view.body.vx*t*seconds/10),
                             RH.projected(r, view, t*seconds/10)[1]-(view.y+view.body.vy*t*seconds/10)) for t in range(11))
            lim = view.body.reach + reach
            f = []
            if speed < RH.STRIDE_SHARE*top: f.append('speed<50%')
            if past < RH.PASSING_SHARE*top: f.append('past<25%')
            if r.vx*view.attack_sign <= 0: f.append('not forward')
            if gap_end > lim: f.append('gap at end of window')
            reasons[tuple(f) or ('ELIGIBLE',)] += 1
            samples.append(dict(speed_share=speed/top, past_share=past/top, gap_end=gap_end, gap_min=gmin, lim=lim, window=seconds))
    except Exception as e:
        reasons[('probe error', type(e).__name__)] += 1
    return out
RH.eligible_reads = eligible_reads
op = MatchDriver.play
MatchDriver.play = lambda self, max_steps=None, progress=None: op(self, steps)
try: R.play('FINAL3_K10_RH', ['Garvian Guardians', 'Ala Apex'], 1)
except Exception as e: print('stopped', type(e).__name__, e)
import statistics as st
print('nearby-teammate checks', sum(reasons.values()))
for k, v in reasons.most_common(12): print(f'{v:6d}  {" + ".join(k)}')
S = samples
if S:
    print('window s median %.2f; limit m median %.2f' % (st.median(s['window'] for s in S), st.median(s['lim'] for s in S)))
    print('speed share median %.2f; >=0.5: %.0f%%; >=0.25: %.0f%%' % (st.median(s['speed_share'] for s in S), 100*sum(s['speed_share']>=.5 for s in S)/len(S), 100*sum(s['speed_share']>=.25 for s in S)/len(S)))
    print('past share >=0.25: %.0f%%' % (100*sum(s['past_share']>=.25 for s in S)/len(S)))
    print('within reach at end of window: %.0f%%; within reach at some point in window: %.0f%%' % (100*sum(s['gap_end']<=s['lim'] for s in S)/len(S), 100*sum(s['gap_min']<=s['lim'] for s in S)/len(S)))
    fast = [s for s in S if s['past_share'] >= .25]
    if fast: print('runners passing >=25%%: n=%d, in reach at end %.0f%%, in reach at some point %.0f%%, also speed>=50%% %.0f%%' % (len(fast), 100*sum(s['gap_end']<=s['lim'] for s in fast)/len(fast), 100*sum(s['gap_min']<=s['lim'] for s in fast)/len(fast), 100*sum(s['speed_share']>=.5 for s in fast)/len(fast)))
