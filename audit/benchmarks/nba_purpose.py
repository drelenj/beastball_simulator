"""Passing-purpose and handoff-shape benchmarks from NBA SportVU tracking (2015-16 sample, linouk23/NBA-Player-Movements).
Passes are inferred: a frame's holder is the player whose position is within 3.5 ft of the ball while the ball is
below 9 ft; a pass is a change of holder between teammates after at least 3 frames with no holder (ball in flight);
a handoff is a change of holder between teammates with at most 2 frames without a holder and giver-receiver gap
under 1.5 m. Same purpose features as the Beastball and Metrica probes; gain = reduction of distance to the attacked basket.
usage: python3 -I nba_purpose.py OUT.json GAME.json [GAME.json ...]"""
import sys, json, math
FT = .3048
BASKETS = ((5.25 * FT, 25 * FT), (88.75 * FT, 25 * FT))
out, files = sys.argv[1], sys.argv[2:]

def lane_clear(a, b, opps):
    dx, dy = b[0] - a[0], b[1] - a[1]; d2 = dx * dx + dy * dy or 1e-9; best = 99.
    for o in opps:
        f = max(0., min(1., ((o[0] - a[0]) * dx + (o[1] - a[1]) * dy) / d2))
        best = min(best, math.hypot(o[0] - a[0] - f * dx, o[1] - a[1] - f * dy))
    return best

passes, handoffs, poss_counts, top = [], [], [], {}
for f in files:
    d = json.load(open(f))
    frames = {}
    for e in d['events']:
        for m in e['moments']:
            if len(m) < 6 or not m[5] or m[5][0][0] != -1 or len(m[5]) != 11: continue
            key = (m[0], -round(m[2], 2))
            if key in frames: continue
            ball = (m[5][0][2] * FT, m[5][0][3] * FT, m[5][0][4] * FT)
            pl = {p[1]: (p[0], p[2] * FT, p[3] * FT) for p in m[5][1:]}
            frames[key] = (m[0], ball, pl)
    keys = sorted(frames)
    # attacked basket per team and quarter: the basket nearer the team's median position while it holds the ball
    holder = []
    for k in keys:
        q, ball, pl = frames[k]; best, bd = None, 3.5 * FT
        if ball[2] < 9 * FT:
            for pid, (tid, x, y) in pl.items():
                dd = math.hypot(x - ball[0], y - ball[1])
                if dd < bd: best, bd = pid, dd
        holder.append(best)
    # debounce: a holder counts only if the same player holds in 3 consecutive frames
    raw = holder; holder = [raw[i] if 0 < i < len(raw) - 1 and raw[i - 1] == raw[i] == raw[i + 1] else None for i in range(len(raw))]
    side = {}
    for k, h in zip(keys, holder):
        if h is None: continue
        q, ball, pl = frames[k]; tid = pl[h][0]
        side.setdefault((tid, q), []).append(pl[h][1])
    attack = {}
    for (tid, q), xs in side.items():
        xs.sort(); med = xs[len(xs) // 2]
        attack[(tid, q)] = BASKETS[1] if med > 47 * FT else BASKETS[0]
    # top speeds: 99.9th percentile of 1-s displacement (25 frames), sampled every 5 frames
    pos = {}
    for k in keys[::5]:
        q, ball, pl = frames[k]
        for pid, (tid, x, y) in pl.items(): pos.setdefault(pid, []).append((k, x, y))
    for pid, tr in pos.items():
        v = [math.hypot(tr[i + 5][1] - tr[i][1], tr[i + 5][2] - tr[i][2]) for i in range(len(tr) - 5)
             if tr[i + 5][0][0] == tr[i][0][0] and abs(tr[i + 5][0][1] - tr[i][0][1] - 1.0) < .05]
        if len(v) > 500: top[(f, pid)] = sorted(v)[int(.999 * (len(v) - 1))]
    def vel(i, pid):
        a, b = frames[keys[max(0, i - 5)]][2].get(pid), frames[keys[i]][2].get(pid)
        dt = (keys[i][1] - keys[max(0, i - 5)][1])
        if not a or not b or dt <= 0: return (0., 0.)
        return ((b[1] - a[1]) / dt, (b[2] - a[2]) / dt)
    # walk holders
    last_h, last_i, since, gap, cur_team, n_pass = None, None, None, 0, None, 0
    for i, h in enumerate(holder):
        if h is None:
            gap += 1; continue
        q, ball, pl = frames[keys[i]]; tid = pl[h][0]
        if h != last_h:
            if last_h is not None and last_i is not None:
                gq, gball, gpl = frames[keys[last_i]]
                if last_h in gpl and gpl[last_h][0] == tid and q == gq:
                    g = gpl[last_h]; goal = attack.get((tid, q))
                    me = (g[1], g[2]); rc = (pl[h][1], pl[h][2])
                    opps = [(p[1], p[2]) for pid, p in gpl.items() if p[0] != tid]
                    mates = [(p[1], p[2]) for pid, p in gpl.items() if p[0] == tid and pid != last_h]
                    near = min(math.dist(o, me) for o in opps)
                    if goal:
                        gdir = (goal[0] - me[0], goal[1] - me[1]); gl = math.hypot(*gdir) or 1
                        run = 25.
                        for o in opps:
                            fwd = ((o[0] - me[0]) * gdir[0] + (o[1] - me[1]) * gdir[1]) / gl
                            lat = abs(((o[0] - me[0]) * gdir[1] - (o[1] - me[1]) * gdir[0]) / gl)
                            if fwd > -2 and lat < fwd * .8 + 3: run = min(run, max(0., math.dist(o, me) - 3.))
                        gain = math.dist(me, goal) - math.dist(rc, goal)
                        reach = [m for m in mates if 4 <= math.dist(m, me) <= 35 and lane_clear(me, m, opps) > 2.5]
                        ahead = [m for m in reach if math.dist(me, goal) - math.dist(m, goal) > 3]
                        hold = (keys[since][1] - keys[last_i][1]) if since is not None else None
                        row = dict(hold=abs(hold) if hold is not None else None, near=near, run=run, gain=gain,
                                   dist=math.dist(me, rc), reach=len(reach), reach_ahead=len(ahead), dgoal=math.dist(me, goal))
                        if gap >= 5 and math.dist(me, rc) > 2:
                            passes.append(row); n_pass += 1
                        elif gap <= 4 and math.dist(me, rc) < 1.5:
                            vr, vg = vel(i, h), vel(last_i, last_h)
                            row.update(rspeed=math.hypot(*vr), rel=math.hypot(vr[0] - vg[0], vr[1] - vg[1]),
                                       rfwd=(vr[0] * gdir[0] + vr[1] * gdir[1]) / gl, rtop=None, rid=h, game=f)
                            handoffs.append(row)
                elif last_h in gpl and gpl[last_h][0] != tid:
                    poss_counts.append(n_pass); n_pass = 0
            since = i
        last_h, last_i, gap = h, i, 0
json.dump(dict(passes=passes, handoffs=handoffs, poss_passes=poss_counts,
               top={f'{k[0]}|{k[1]}': v for k, v in top.items()}), open(out, 'w'))
print(len(passes), 'passes', len(handoffs), 'handoffs', len(poss_counts), 'possessions', len(top), 'players')
