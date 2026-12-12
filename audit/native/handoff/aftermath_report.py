"""Summarise aftermath.py outputs. usage: python3 aftermath_report.py LABEL:file1,file2 [LABEL:files ...]"""
import sys, json, statistics as stt, bisect

def q(xs, f):
    xs = sorted(xs); return xs[int(f * (len(xs) - 1))] if xs else float('nan')

def summary(name, S, games):
    if not S:
        print(f'  {name:28s} n=0'); return
    g = [s['gain'] for s in S]; p = [s['pts'] for s in S if s['pts'] is not None]
    ends = {}
    for s in S: ends[s['end']] = ends.get(s['end'], 0) + 1
    top = ', '.join(f'{k} {100*v/len(S):.0f}%' for k, v in sorted(ends.items(), key=lambda kv: -kv[1])[:4])
    print(f'  {name:28s} n={len(S):4d} ({len(S)/games/2:5.1f}/team-game)  gain med {q(g,.5):5.1f} m  p25 {q(g,.25):5.1f}  p75 {q(g,.75):5.1f}'
          f'  >=5 m {100*sum(x>=5 for x in g)/len(g):3.0f}%  held med {q([s["dur"] for s in S],.5):.2f}s'
          f'  speed@start med {q([s["speed_share"] for s in S],.5):.2f}  nearest def med {q([s["near"] for s in S],.5):4.1f} m'
          f'  poss pts {stt.mean(p):.2f}\n      ends: {top}')

def score_reads(G):
    out = dict(give=[], keep=[])
    for d in G:
        ts = [t for t, _, _ in d['trace']]
        spells = d['spells']
        for e in d['read_handoff']:
            if e['event'] != 'read_handoff_decision' or e['choice'] not in ('give', 'keep'):
                continue
            t = e['live_ms']; i = max(0, bisect.bisect_right(ts, t) - 1); x_t = d['trace'][i][1]
            who = e['actor'] if e['choice'] == 'keep' else e['reads'][0]['runner'] if len(e['reads']) == 1 else None
            if e['choice'] == 'give':
                who = next((r['runner'] for r in e['reads'] if r['give'] >= max(rr['give'] for rr in e['reads'])), who)
            sp = next((s for s in spells if s['holder'] == who and s['t'] <= t + 600 and s['t'] + 1000 * s['dur'] >= t), None)
            if sp is None:
                continue
            x_end = sp['x0'] + sp['gain'] * sp['sg']
            out[e['choice']].append(dict(gain=(x_end - x_t) * sp['sg'], pts=sp['pts'], end=sp['end']))
    return out

for arg in sys.argv[1:]:
    label, files = arg.split(':', 1)
    G = [json.load(open(f)) for f in files.split(',')]
    print(f'\n{label}: {len(G)} games, scores ' + '; '.join(f"{d['score']['A']}-{d['score']['B']}" for d in G))
    S = [s for d in G for s in d['spells']]
    prev = {}
    after_pass = []; other = []; H = []
    for d in G:
        sp = d['spells']
        for i, s in enumerate(sp):
            prev = sp[i-1] if i and sp[i-1]['team'] == s['team'] else None
            if prev and prev['end'] == 'handoff':
                hc = [e for e in d.get('read_handoff', []) if e['event'] == 'handoff_complete' and e['receiver'] == s['holder'] and abs(e['live_ms'] - s['t']) <= 300]
                s['kind'] = hc[0].get('kind', 'untagged') if hc else 'untagged'
                H.append(s)
            elif prev and prev['end'] == 'pass': after_pass.append(s)
            else: other.append(s)
    summary('after handoff', H, len(G))
    summary('  receiver moving >=25% top', [s for s in H if s['speed_share'] >= .25], len(G))
    summary('  receiver slower', [s for s in H if s['speed_share'] < .25], len(G))
    for kind in sorted({s.get('kind') for s in H}):
        summary(f'  kind: {kind}', [s for s in H if s.get('kind') == kind], len(G))
    summary('after pass caught', after_pass, len(G))
    summary('other gains of the ball', other, len(G))
    R = score_reads(G)
    for k in ('give', 'keep'):
        v = R[k]
        if v:
            g = [x['gain'] for x in v]; p = [x['pts'] for x in v if x['pts'] is not None]
            print(f'  read {k}: n={len(v)} gain from the read to end of spell med {q(g,.5):.1f} m (p25 {q(g,.25):.1f}, p75 {q(g,.75):.1f}), poss pts {stt.mean(p) if p else float("nan"):.2f}')
