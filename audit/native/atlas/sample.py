"""Recompute paired evidence from the one- and four-lane game files."""
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
from statistics import mean, stdev

from audit.native.rh48.evidence import shot_clock_turnovers
from .league_table import build

ROOT = Path(__file__).parent


def measures(game):
    counts = Counter()
    rows = game['play_calls']
    assert len({r['restart_id'] for r in rows})==len(rows)
    assert len(rows)==sum(r['kind'] in ('snap40','scrim') for r in rows)
    for r in rows:
        for index,role in enumerate(('offence','defence')):
            counts['/'.join((role,*r[role]))] += 1
            if role in r['fallbacks']:
                counts['/'.join(('fallback',role,*r['requested'][index],r['fallbacks'][role]))] += 1
        counts['end/'+r['result']['reason']] += 1
        for usage in r['result']['archers'].values():
            counts['called/arrows'] += usage['arrows']
            counts['called/freezes'] += usage['freezes']
    for t in game['box_score']['teams']:
        for key in ('handoffs','handoffs_planned','handoffs_coordinated','handoffs_opportunity',
                    'arrows_fired','freezes'):
            counts[key] += t[key]
    counts['play_clock'] = sum(shot_clock_turnovers(game).values())
    counts['snaps'] = len(rows)
    counts['fallback_sides'] = sum(len(r['fallbacks']) for r in rows)
    return counts


def main():
    games = []
    proof = []
    for seed in range(1,5):
        name = f'ga-s{seed:02d}.json.gz'
        a,b = [(ROOT/d/'games'/name).read_bytes() for d in ('one','four')]
        assert a==b, name
        game = json.loads(gzip.decompress(a))
        assert game['seed']==seed and game['config']=='FINAL4_K10_PC'
        games.append(game)
        proof.append(dict(sha256=sha256(a).hexdigest(), **{k:game[k] for k in (
            'seed','score','steps','trace_hash','state_hash','config_digest','status','invariants')}))
    table = build(games)
    metrics = [measures(g) for g in games]
    stats = {}
    for key in sorted(set().union(*metrics)):
        totals = [m[key] for m in metrics]
        stats[key] = dict(totals=totals,per_team_game=mean(totals)/2,se=stdev(totals)/4)
    for name, data in [('sample',dict(games=proof,measures=stats)), ('league_table',table)]:
        (ROOT/(name+'.json')).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    main()
