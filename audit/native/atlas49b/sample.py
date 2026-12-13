"""Audit saved calls and publish RB-3.49b tables without replaying games."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import gzip
import json
import math
from pathlib import Path
from statistics import mean, stdev

from audit.native.rh48.evidence import shot_clock_turnovers
from audit.native.soak.run import BOOK, preflight_reference
from native.rulebook.adaptive import SHA

ROOT = Path(__file__).parent
ROLES = ('offence','defence')


def read(lane, seed):
    path = ROOT/lane/'games'/f'ga-s{seed:02d}.json.gz'
    return json.loads(gzip.decompress(path.read_bytes()))


def key(row):
    return row['bucket'], '/'.join(row['offence'][:2]), '/'.join(row['defence'])


def check(game, prior, epv):
    assert game['status']=='final' and game['invariants']=='passed'
    calls = game['play_calls']
    assert len({row['restart_id'] for row in calls})==len(calls)
    seen = defaultdict(list)
    for i,row in enumerate(calls):
        b,o,d = key(row)
        team = row['team']
        other = 'B' if team=='A' else 'A'
        points = row['result']['points']
        reward = points[team]-points[other]-epv[b]
        if i+1<len(calls) and calls[i+1]['period']==row['period']:
            following = calls[i+1]
            reward += (1 if following['team']==team else -1)*epv[following['bucket']]
        assert reward==row['reward'],row['restart_id']
        history = seen[b,o,d]
        for t,call in ((team,o),(other,d)):
            data = row['coaching'][t]
            if game['config'].endswith('_AR') and t!=('A' if game['seed']%2 else 'B'):
                assert data=={'policy':'random'}
                continue
            assert data['policy']=='adaptive' and data['rating']==100
            values = data['values']
            assert math.isclose(sum(data['opponent_mix'].values()),1)
            assert data['n']==len(history)
            # Match the running accumulator's chronological floating-point additions.
            total = 0.
            for value in history:
                total += value
            assert data['posterior_mean']==(5*prior[b,o,d]+total)/(5+len(history))
            assert set(values)=={c[1 if t==team else 2] for c in prior if c[0]==b}
            assert call==max(values,key=values.get) or row['fallbacks']
            assert data['differed']==(call!=data['prior_best']) or row['fallbacks']
        history.append(reward)


def ratio(n,d):
    return n/d if d else None


def stats(xs):
    return dict(mean=mean(xs),se=stdev(xs)/math.sqrt(len(xs)))


def metrics(game):
    counts = Counter()
    for row in game['play_calls']:
        counts['calls'] += 1
        counts['fallbacks'] += len(row['fallbacks'])
        for t,data in row['coaching'].items():
            role = 'offence' if t==row['team'] else 'defence'
            counts[role+'_different'] += int(data['differed'])
    for t in game['box_score']['teams']:
        for k in ('handoffs','handoffs_planned','handoffs_coordinated','handoffs_opportunity',
                  'arrows_fired','freezes'):
            counts[k] += t[k]
    counts['play_clock'] = sum(shot_clock_turnovers(game).values())
    return dict(counts)


def tables(games,prior):
    # Every legal comparison including zero-count rows. Reward is always
    # signed for the offence, as in the prior. Shares pool snap counts.
    rows = []
    for role in ROLES:
        column = 1 if role=='offence' else 2
        for b in ['ALL',*sorted({c[0] for c in prior})]:
            legal = sorted({c[column] for c in prior if b=='ALL' or c[0]==b})
            grouped = defaultdict(list)
            halves = Counter()
            for g in games:
                for r in g['play_calls']:
                    if b!='ALL' and r['bucket']!=b:
                        continue
                    h = 1 if r['period']<=2 else 2 if r['period']<=4 else 3
                    halves[h] += 1
                    grouped[key(r)[column]].append((g['seed'],h,r['reward']))
            for call in legal:
                plays = grouped[call]
                n = len(plays)
                count = Counter(x[0] for x in plays)
                per_game = [count[g['seed']]/2 for g in games]
                rewards = [v for _,_,v in plays]
                rows.append(dict(role=role,bucket=b,call=call,n=n,
                                 per_team_game=mean(per_game),se=stats(per_game)['se'],
                                 first_half=ratio(sum(h==1 for _,h,_ in plays),halves[1]),
                                 second_half=ratio(sum(h==2 for _,h,_ in plays),halves[2]),
                                 mean_reward=mean(rewards) if n else None,
                                 reward_se=stats(rewards)['se'] if n>1 else None))
    with (ROOT/'calls.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    src = (ROOT/'prior.json').read_bytes()
    assert sha256(src).hexdigest()==SHA
    table = json.loads(src)
    priors = {key(row):row['prior'] for row in table['joint']}
    epv = {b:r['epv'] for b,r in table['epv'].items()}
    games = []
    for seed in range(1,5):
        a,b = [(ROOT/d/'games'/f'ga-s{seed:02d}.json.gz').read_bytes() for d in ('one','four')]
        assert a==b
        g = read('one',seed)
        assert g['seed']==seed and g['config']=='FINAL4_K10_ATLAS'
        check(g,priors,epv)
        games.append(g)
    ar = read('ar',1)
    check(ar,priors,epv)
    for g in (games[0],ar):
        ref = preflight_reference(g['config'],BOOK)
        assert all(g[k]==v for k,v in ref.items())
    tables(games,priors)
    rows = [dict(**{k:g[k] for k in ('seed','score','steps','trace_hash','state_hash','config_digest',
                                     'status','invariants')},**metrics(g)) for g in games]
    results = dict(games=rows,per_team_game={k:stats([r[k]/2 for r in rows]) for k in metrics(games[0])})
    (ROOT/'sample.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    main()
