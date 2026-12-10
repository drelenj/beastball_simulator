import sys, json, collections
root, cfg, ta, tb, seed, steps, out = sys.argv[1:8]
sys.path.insert(0, root)
import native.prism_core as PC
from native.run import MatchDriver
from audit.native.soak import run as R
rec = []
orig = PC.Menu.choose
def choose(self, name, options, *a, **k):
    sel = orig(self, name, options, *a, **k)
    if name == 'carrier':
        rec.append(dict(opts=[(o.label, round(o.value, 3)) for o in options], chosen=sel.label, chosen_value=round(sel.value, 3)))
    return sel
PC.Menu.choose = choose
op = MatchDriver.play
MatchDriver.play = lambda self, max_steps=None, progress=None: op(self, int(steps))
try: R.play(cfg, [ta, tb], int(seed))
except Exception as e: print('stopped', type(e).__name__, str(e)[:120])
json.dump(rec, open(out, 'w')); print(len(rec), 'carrier decisions')
