"""Passing-purpose benchmarks from Metrica sample games, with the same definitions as the Beastball probe
(audit/native/value/purpose.py): open run ahead in a forward cone (|dy| < 0.8*fwd + 3, minus 3 m),
nearest opponent, hold time since the passer gained the ball, gain toward the attacked goal, teammates
reachable through an open lane (4-35 m away, no opponent within 2.5 m of the straight line), and ahead (>3 m).
usage: python3 -I metrica_purpose.py DATA_DIR OUT.json   (DATA_DIR holds Sample_Game_1, Sample_Game_2)"""
import sys, csv, json, math, statistics as st
L, W = 105., 68.
root, out = sys.argv[1], sys.argv[2]

def load_tracking(path):
    with open(path) as f:
        r = csv.reader(f); next(r); jerseys = next(r); head = next(r)
        cols = {}
        for i, h in enumerate(head):
            if h.startswith('Player') or h == 'Ball': cols[h] = i
        frames = {}
        for row in r:
            fr = int(row[1]); pos = {}
            for name, i in cols.items():
                try:
                    x, y = float(row[i]), float(row[i + 1])
                except (ValueError, IndexError):
                    continue
                if math.isnan(x) or math.isnan(y): continue
                pos[name] = ((x - .5) * L, (.5 - y) * W)
            frames[fr] = (int(row[0]), pos)
    return frames

def lane_clear(a, b, opps):
    dx, dy = b[0] - a[0], b[1] - a[1]; d2 = dx * dx + dy * dy or 1e-9; best = 99.
    for o in opps:
        f = max(0., min(1., ((o[0] - a[0]) * dx + (o[1] - a[1]) * dy) / d2))
        best = min(best, math.hypot(o[0] - a[0] - f * dx, o[1] - a[1] - f * dy))
    return best

rows, poss_passes, speeds = [], [], {}
for g in ('Sample_Game_1', 'Sample_Game_2'):
    d = f'{root}/{g}/{g}'
    home, away = load_tracking(d + '_RawTrackingData_Home_Team.csv'), load_tracking(d + '_RawTrackingData_Away_Team.csv')
    # top speed per player: 99th percentile of 1-second displacement
    for team, tr in (('Home', home), ('Away', away)):
        keys = sorted(tr)
        for name in {n for _, p in list(tr.values())[:1] for n in p} | {n for fr in keys[::500] for n in tr[fr][1]}:
            if name == 'Ball': continue
            v = []
            for k in keys[::5]:
                a, b = tr.get(k), tr.get(k + 25)
                if a and b and name in a[1] and name in b[1]:
                    v.append(math.dist(a[1][name], b[1][name]))
            if len(v) > 200: speeds[(g, team, name)] = sorted(v)[int(.99 * (len(v) - 1))]
    # attack direction per team and period: own goalkeeper (first listed player) side
    def gk_x(tr, period):
        xs = [p[next(iter(p))][0] for fr, (pe, p) in list(tr.items())[::250] if pe == period and p]
        return st.median(xs)
    sign = {}
    for period in (1, 2):
        sign[('Home', period)] = 1. if gk_x(home, period) < 0 else -1.
        sign[('Away', period)] = -sign[('Home', period)]
    with open(d + '_RawEventsData.csv') as f:
        ev = list(csv.DictReader(f))
    last_receive = {}
    cur_team, n_pass = None, 0
    for e in ev:
        t, typ, period, fr = e['Team'], e['Type'], int(e['Period']), int(e['Start Frame'])
        if typ in ('PASS', 'SHOT', 'RECOVERY', 'BALL LOST', 'SET PIECE'):
            if t != cur_team:
                if cur_team is not None: poss_passes.append(n_pass)
                cur_team, n_pass = t, 0
        if typ == 'BALL OUT' or (typ == 'SHOT'):
            if cur_team is not None: poss_passes.append(n_pass + (typ == 'SHOT' and 0)); cur_team, n_pass = None, 0
        if typ in ('RECOVERY', 'SET PIECE'):
            last_receive[e['From']] = int(e['Start Time [s]'].split('.')[0]) if False else float(e['Start Time [s]'])
        if typ != 'PASS':
            continue
        n_pass += 1
        mine, theirs = (home, away) if t == 'Home' else (away, home)
        if fr not in mine or fr not in theirs: continue
        mp, tp = mine[fr][1], theirs[fr][1]
        who = e['From']
        if who not in mp: continue
        me = mp[who]; sg = sign[(t, period)]
        opps = [p for n, p in tp.items() if n != 'Ball']
        mates = [p for n, p in mp.items() if n not in ('Ball', who)]
        near = min((math.dist(o, me) for o in opps), default=99.)
        run = 25.
        for o in opps:
            fwd = (o[0] - me[0]) * sg
            if fwd > -2 and abs(o[1] - me[1]) < fwd * .8 + 3:
                run = min(run, max(0., math.dist(o, me) - 3.))
        reach = [m for m in mates if 4. <= math.dist(m, me) <= 35. and lane_clear(me, m, opps) > 2.5]
        ahead = [m for m in reach if (m[0] - me[0]) * sg > 3.]
        try:
            ex, ey = (float(e['End X']) - .5) * L, (.5 - float(e['End Y'])) * W
            sx = (float(e['Start X']) - .5) * L
            gain = (ex - sx) * sg; dist = math.hypot(ex - sx, ey - (.5 - float(e['Start Y'])) * W)
        except ValueError:
            gain = dist = None
        t0 = float(e['Start Time [s]'])
        hold = t0 - last_receive[who] if who in last_receive and t0 - last_receive[who] < 30 else None
        dgoal = (L / 2 - me[0]) if sg > 0 else (me[0] + L / 2)
        rows.append(dict(game=g, team=t, hold=hold, near=near, run=run, reach=len(reach), reach_ahead=len(ahead),
                         gain=gain, dist=dist, dgoal=dgoal))
        if e['To']:
            try: last_receive[e['To']] = float(e['End Time [s]'])
            except ValueError: pass
    if cur_team is not None: poss_passes.append(n_pass)
json.dump(dict(passes=rows, poss_passes=poss_passes, top_speed_mps=list(speeds.values())), open(out, 'w'))
print(len(rows), 'passes', len(poss_passes), 'possessions', len(speeds), 'player speed samples')
