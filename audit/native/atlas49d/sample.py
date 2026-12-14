"""Verify the two lane layouts and aggregate RB-3.49d with no simulation."""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, stdev

from audit.native.rh48.evidence import shot_clock_turnovers
from audit.native.soak.run import BOOK, CONFIGS, DEFAULT_TEAMS, preflight_reference
from native.rulebook.adaptive import load
from native.rulebook.playbook import ALIGNMENTS, DEFENCE, FORMATIONS, OFFENCE, legal_calls

ROOT = Path(__file__).parent
CATEGORIES = dict(formation=FORMATIONS, play=OFFENCE, alignment=ALIGNMENTS, scheme=DEFENCE)
KINDS = ('planned','coordinated','opportunity')


def count_call(counts, offence, defence):
    for label,key in zip(CATEGORIES, (*offence[:2],*defence[:2]), strict=True):
        counts[label+'/'+key] += 1


def aggregate(g):
    flags = CONFIGS[g['config']]
    eb = 'atlas_eb2' in flags
    cells, _, weights = load(v2=True)
    observed = defaultdict(list)
    counts, requests, reasons = Counter(), Counter(), Counter()
    for row in g['play_calls']:
        assert row['version']=='atlas/3'
        off, defence = tuple(row['offence']),tuple(row['defence'])
        assert off[0]==row['formation'] and defence[0]==row['alignment']
        assert row['codex_proposed']['formation']==FORMATIONS[off[0]].get('codex_proposed', False)
        a,d = legal_calls(row['kind'],row['distance'],flags)
        assert off in a and defence in d
        count_call(counts,off,defence)
        count_call(requests,*row['requested'])
        if row['fallbacks']:
            for reason in set(row['fallbacks'].values()):
                reasons[reason] += 1
        else:
            assert [list(off),list(defence)]==row['requested']
        if eb:
            key = row['bucket'],off[:2],defence
            prior,_ = cells[key]
            for t,c in row['coaching'].items():
                role = 'offence' if row['team']==t else 'defence'
                w = weights[role]
                assert c['policy']=='adaptive_eb' and c['n0']==w
                assert c['n']==len(observed[key])
                mu = (w*prior+sum(observed[key]))/(w+c['n'])
                assert isclose(c['posterior_mean'],mu,abs_tol=1e-12)
                assert isclose(sum(c['opponent_mix'].values()),1)
                expected = '/'.join(row['requested'][0][:2] if role=='offence' else row['requested'][1])
                assert max(c['values'],key=c['values'].get)==expected
            observed[key].append(row['reward'])
    for team in g['box_score']['teams']:
        assert sum(team['handoffs_'+k] for k in KINDS)==team['handoffs']
        for k in KINDS:
            counts['handoffs/'+k] += team['handoffs_'+k]
    counts['clock'] = sum(shot_clock_turnovers(g).values())
    counts['fallbacks'] = sum(bool(r['fallbacks']) for r in g['play_calls'])
    return dict(seed=g['seed'],score=g['score'],snaps=len(g['play_calls']),
                reasons=reasons,counts=counts,requested=requests)


def arm(config,n,one,four):
    games = []
    for seed in range(1,n+1):
        filename = f'ga-s{seed:02d}.json.gz'
        data = (ROOT/one/'games'/filename).read_bytes()
        assert data==(ROOT/four/'games'/filename).read_bytes()
        g = json.loads(gzip.decompress(data))
        assert g['status']=='final' and g['invariants']=='passed'
        assert g['seed']==seed and g['config']==config and tuple(g['teams'])==tuple(DEFAULT_TEAMS)
        if seed==1:
            assert all(g[k]==v for k,v in preflight_reference(config,BOOK).items())
        games.append(dict(aggregate(g),file_sha256=sha256(data).hexdigest()))
    snaps = sum(g['snaps'] for g in games)
    totals = {}
    keys = [label+'/'+k for label,domain in CATEGORIES.items() for k in domain]
    for key in keys+['handoffs/'+k for k in KINDS]+['clock','fallbacks']:
        xs = [row['counts'][key]/2 for row in games]
        count = int(2*sum(xs))
        totals[key] = dict(n=count,per_team_game=mean(xs),se=stdev(xs)/sqrt(n))
        if key in keys:
            totals[key].update(share=count/snaps, requested=sum(r['requested'][key] for r in games))
    return dict(config=config,snaps=snaps,games=games,metrics=totals)


if __name__=='__main__':
    sample = dict(pc=arm('FINAL4_K10_PC3',4,'one','four'),eb=arm('FINAL4_K10_ATLAS_EB2',2,'eb','eb4'))
    (ROOT/'sample.json').write_text(json.dumps(sample,indent=2,sort_keys=True)+'\n')
