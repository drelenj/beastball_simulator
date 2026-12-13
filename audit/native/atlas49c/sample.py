"""Regenerate RB-3.49c sample.json from the saved games, without replay."""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, stdev

from audit.native.rh48.evidence import shot_clock_turnovers
from audit.native.soak.run import BOOK, preflight_reference
from native.rulebook.adaptive import EB_SHA
from native.rulebook.playbook import DEFENCE, OFFENCE

ROOT = Path(__file__).parent


def record(lane, seed):
    return (ROOT/lane/'games'/f'ga-s{seed:02d}.json.gz').read_bytes()


def game(lane, seed):
    g = json.loads(gzip.decompress(record(lane,seed)))
    assert g['status']=='final' and g['invariants']=='passed'
    assert g['seed']==seed
    if seed==1:
        ref = preflight_reference(g['config'],BOOK)
        assert all(g[k]==v for k,v in ref.items())
    return g


def sample_pc(g):
    counts = Counter()
    reasons = Counter()
    for row in g['play_calls']:
        counts[row['offence'][1]] += 1
        counts['def_'+row['defence'][0]] += 1
        for side,reason in row['fallbacks'].items():
            call = row['requested'][int(side=='defence')]
            reasons['/'.join((*call,reason))] += 1
        if row['offence'][1]!='READ':
            continue
        read = row['read']
        mesh,meet,decision,give = (read[k] for k in ('mesh','meet','decision','handoff'))
        counts['mesh'] += bool(mesh)
        counts['secure'] += bool(meet)
        if decision:
            assert mesh and meet and meet['runner']==decision['runner']
            counts['on_time'] += decision['t_ms']==meet['scheduled_read_ms']
            counts[decision['choice']] += 1
            counts['read_decision'] += 1
        if give:
            assert decision['choice']=='give'
            counts['planned_start'] += 1
            if give.get('outcome')=='handoff_complete':
                assert give['catch_speed_mps']>=0.
                counts['planned_complete'] += 1
    counts['clock'] = sum(shot_clock_turnovers(g).values())
    for team in g['box_score']['teams']:
        kinds = ['handoffs_'+k for k in ('planned','coordinated','opportunity')]
        assert sum(team[k] for k in kinds)==team['handoffs']
        for k in kinds:
            counts[k] += team[k]
    return dict(seed=g['seed'],score=g['score'],snaps=len(g['play_calls']),
                fallbacks=dict(reasons),counts=dict(counts))


def sample_eb(g,table):
    joint = {(c['bucket'],tuple(c['offence']),tuple(c['defence'])):c['prior'] for c in table['joint']}
    stats = Counter()
    seen = defaultdict(list)
    for row in g['play_calls']:
        key = (row['bucket'],tuple(row['offence'][:2]),tuple(row['defence']))
        for t,c in row['coaching'].items():
            role = 'offence' if t==row['team'] else 'defence'
            eb = not g['config'].endswith('_AR') or t==('A' if g['seed']%2 else 'B')
            w = table['eb'][role]['n0'] if eb else 5
            assert c['policy']==('adaptive_eb' if eb else 'adaptive')
            assert c.get('n0',5)==w
            assert c['n']==len(seen[key])
            assert isclose(c['posterior_mean'],(w*joint[key]+sum(seen[key]))/(w+c['n']),abs_tol=1e-12)
            assert isclose(sum(c['opponent_mix'].values()),1)
            assert max(c['values'],key=c['values'].get)=='/'.join(row[role][:2])
            stats[role] += c['differed']
        seen[key].append(row['reward'])
    return dict(seed=g['seed'],score=g['score'],snaps=len(g['play_calls']),different=dict(stats))


def main():
    prior = (ROOT/'prior.json').read_bytes()
    assert sha256(prior).hexdigest()==EB_SHA
    table = json.loads(prior)
    pc = [sample_pc(game('one',i)) for i in range(1,5)]
    eb = [sample_eb(game('eb',i),table) for i in (1,2)]
    ar = sample_eb(game('ar',1),table)
    hashes = {}
    for i in range(1,5):
        data = record('one',i)
        assert data==record('four',i)
        hashes[i] = sha256(data).hexdigest()
    metrics = {}
    keys = set(OFFENCE) | {'def_'+d for d in DEFENCE} | {'give','keep','other'}
    for g in pc:
        keys.update(g['counts'])
    for k in keys:
        xs = [row['counts'].get(k,0)/2 for row in pc]
        metrics[k] = dict(total=int(sum(xs)*2),mean=mean(xs),se=stdev(xs)/sqrt(len(xs)))
    summary = dict(pc=pc,per_team_game=metrics,eb=eb,ar=ar,one_and_four_sha256=hashes)
    (ROOT/'sample.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    main()
