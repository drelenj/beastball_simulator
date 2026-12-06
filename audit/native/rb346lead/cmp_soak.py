"""League soak summary and A/B comparison.
usage: python3 cmp_soak.py WORKBOOK <git-ref>:<results-dir> [<git-ref>:<results-dir> ...]
Per team-game means with SE clustered by game; parity slope = OLS of margin on
minutes-weighted OVR 0.422 difference."""
import sys, json, gzip, subprocess, math, collections
import numpy as np, openpyxl

def ovr_table(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb['Player Ratings']; rows = ws.iter_rows(values_only=True); hdr = next(rows)
    i, j = hdr.index('Player ID'), hdr.index('OVR 0.422')
    return {r[i]: r[j] for r in rows if r[i]}

def games(spec):
    ref, d = spec.split(':', 1)
    names = subprocess.run(['git', 'ls-tree', '--name-only', f'{ref}:{d}/games'], capture_output=True, text=True, check=True).stdout.split()
    for n in names:
        raw = subprocess.run(['git', 'show', f'{ref}:{d}/games/{n}'], capture_output=True, check=True).stdout
        yield json.loads(gzip.decompress(raw))

def summarise(spec, ovr):
    T = collections.defaultdict(list); X = []; M = []; within5 = 0; n = 0
    for g in games(spec):
        if g.get('status') != 'final': continue
        b = g['box_score']; n += 1
        tm = {t['team']: t for t in b['teams'] if t.get('player') == 'TEAM TOTAL'}
        w = {}
        for side in 'AB':
            ps = [p for p in b['players'] if p['team'] == side and p.get('minutes')]
            mins = sum(p['minutes'] for p in ps)
            w[side] = sum(p['minutes'] * ovr.get(p['player'].split(':', 1)[1], 0) for p in ps) / mins
        a, bb = g['score']['A'], g['score']['B']
        within5 += abs(a - bb) <= 5
        X.append(w['A'] - w['B']); M.append(a - bb)
        for side in 'AB':
            t = tm[side]; o = tm['B' if side == 'A' else 'A']
            tob = t.get('turnovers_by_type', {})
            rec = dict(
                points=t['points'], possessions=t['possessions'],
                carry_pts=t['scoring_points_by_method'].get('carry', 0),
                attempts=t['possessions_ending_in_attempt'],
                attempt_share=t['possessions_ending_in_attempt'] / max(t['possessions'], 1),
                save_rate_faced=t['saves'] / max(t['shots_faced'], 1),
                passes=t['passes_attempted'], handoffs=t['handoffs'],
                ints_thrown=t['interceptions_thrown'], fumbles=t['fumbles'],
                tackles_att=t['tackles_attempted'], tackles_made=t['tackles_made'],
                takedowns=t['takedowns'], strips=t['strips'],
                physical_blocks=t['physical_blocks'], carry_attempts=t['carry_attempts'],
                arrows=t['arrows_fired'], freezes=t['freezes'],
                minor_fouls=t.get('minor_fouls', 0),
                tov_boundary=tob.get('out_of_bounds', 0), tov_int=tob.get('interception', 0),
                tov_tackle=tob.get('tackle', 0), tov_fumble=tob.get('fumble', 0),
                tov_strip=tob.get('strip', 0), tov_clock=tob.get('play_clock', 0),
                tov_zone=tob.get('zone_violation', 0),
                distance_km=t['distance_m'] / 1000,
            )
            for k, v in rec.items(): T[k].append(v)
    X = np.array(X); M = np.array(M); A = np.c_[np.ones_like(X), X]
    beta, res, *_ = np.linalg.lstsq(A, M, rcond=None)
    s2 = ((M - A @ beta) ** 2).sum() / (len(M) - 2)
    se = math.sqrt(s2 * np.linalg.inv(A.T @ A)[1, 1])
    out = {k: (float(np.mean(v)), float(np.std(v, ddof=1) / math.sqrt(len(v) / 2 * 1.0)) ) for k, v in T.items()}
    out['slope'] = (float(beta[1]), se); out['within5'] = (within5 / n, math.sqrt(within5 / n * (1 - within5 / n) / n)); out['games'] = (n, 0)
    return out

if __name__ == '__main__':
    ovr = ovr_table(sys.argv[1]); res = [summarise(s, ovr) for s in sys.argv[2:]]
    keys = list(res[0].keys())
    print('metric'.ljust(18) + ''.join(f'{s.split(":")[1].split("/")[-1][:24]:>28}' for s in sys.argv[2:]) + ('     delta (z)' if len(res) == 2 else ''))
    for k in keys:
        line = k.ljust(18) + ''.join(f'{r[k][0]:>18.3f} ± {r[k][1]:<7.3f}' for r in res)
        if len(res) == 2 and k != 'games':
            d = res[1][k][0] - res[0][k][0]; se = math.hypot(res[0][k][1], res[1][k][1])
            line += f'  {d:+9.3f} ({d / se if se else 0:+.1f})'
        print(line)
