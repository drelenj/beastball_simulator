"""Offline ATLAS table. Usage: python -m audit.native.atlas.league_table DIR OUTPUT.json"""
import argparse
from bisect import bisect_right
from collections import defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean, variance

import numpy as np


def samples(game):
    """One target per called snap. Also price handovers without a called snap.

    Possession timing comes from the authoritative ledger, not from the next
    award (there can be multiple live changes before a whistle).
    """
    box = game['box_score']
    poss = box['possessions']
    starts = [p['start_ms'] for p in poss]
    calls = game['play_calls']
    # An award may precede formation by the kernel's 1 ms yield. A
    # period opener can also span a timeout. Boundary handovers are tosses
    # even when the previous play itself began on a toss.
    opening = set()
    labels = ['toss' if i and poss[i-1]['end_reason'] in ('boundary','out_of_bounds')
              else 'live' for i in range(len(poss))]
    previous_period = None
    indexed = []
    for call in calls:
        i = bisect_right(starts, call['t_ms']) - 1
        if i < 0 or poss[i]['team'] != call['team']:
            raise ValueError(f"unmatched snap {game['game_id']} {call['restart_id']}")
        indexed.append((i,call))
        period = call['restart_id'].split('/')[0]
        if period != previous_period:
            opening.add(i)
            previous_period = period
        if call['tackles']==0 and (call['t_ms']-starts[i] <= 1 or i in opening):
            labels[i] = call['bucket']

    def handover(i):
        if i+1 < len(poss) and i+1 not in opening and poss[i]['end_reason']!='period_end':
            return labels[i+1]
        return None

    for i,p in enumerate(poss):
        if labels[i] in ('live','toss'):
            yield labels[i], p['points']-p['opponent_points'], handover(i)
    for i,call in indexed:
        end = starts[i+1] if i+1<len(starts) else float('inf')
        points = sum(pts if team==call['team'] else -pts
                     for t,team,pts,_ in box['scores'] if call['t_ms'] < t <= end)
        yield call['bucket'], points, handover(i)


def empirical_bayes(samples, minimum=30):
    """One observation per snap. Pool mirrors, then weight eligible groups equally."""
    strata = defaultdict(list)
    for team, bucket, call, reward in samples:
        strata[bucket,call].append(reward)
    centres = {key:mean(xs) for key,xs in strata.items()}
    groups = defaultdict(list)
    for team, bucket, call, reward in samples:
        groups[team,call].append(reward-centres[bucket,call])
    eligible = [xs for xs in groups.values() if len(xs)>=minimum]
    between = variance(mean(xs) for xs in eligible)
    noise = mean(variance(xs)/len(xs) for xs in eligible)
    tau2 = max(0.,between-noise)
    play_var = variance(row[-1] for row in samples)
    # None denotes a degenerate, fully pooled prior (no detectable spread).
    return dict(play_variance=play_var, groups=len(eligible), minimum=minimum,
                group_variance=between, sampling_variance=noise, tau2=tau2,
                n0=play_var/tau2 if tau2 else None)


def build(games, source_run=None, eb=False):
    if eb and not source_run:
        raise ValueError('EB requires the source run')
    teams = []
    observations = defaultdict(list)
    targets = defaultdict(list)
    calls = []
    next_snaps = []
    ids = set()
    for game in games:
        if (game['status']!='final' or game['invariants']!='passed' or
                game['game_id'] in ids or not game['play_calls']):
            raise ValueError(game['game_id'])
        ids.add(game['game_id'])
        for bucket, points, after in samples(game):
            targets[bucket].append((points,after))
        rows = game['play_calls']
        if eb:
            teams.extend([game['teams']]*len(rows))
        calls.extend(rows)
        next_snaps.extend([*rows[1:],None])
    if not calls:
        raise ValueError('no calls')
    # V(b) + E[V(handover) | b] = E[remaining net points | b].
    keys = sorted(targets)
    matrix = np.eye(len(keys))
    rhs = []
    for i,b in enumerate(keys):
        rhs.append(mean(p for p,_ in targets[b]))
        for _,after in targets[b]:
            if after:
                matrix[i,keys.index(after)] += 1/len(targets[b])
    values = dict(zip(keys,map(float,np.linalg.solve(matrix,rhs))))
    rewards = defaultdict(list)
    joint = defaultdict(list)
    for index,(row, following) in enumerate(zip(calls,next_snaps,strict=True)):
        b, result, team = row['bucket'], row['result'], row['team']
        points = result['points']
        reward = points[team]-points['B' if team=='A' else 'A']-values[b]
        # Calls exclude tosses. For the play reward use the next *snap*
        # in this period. Never carry a value over an intermission.
        if following and following['restart_id'].split('/')[0]==row['restart_id'].split('/')[0]:
            reward += (1 if following['team']==team else -1)*values[following['bucket']]
        if source_run:
            joint[b,tuple(row['offence'][:2]),tuple(row['defence'])].append(reward)
        for side in ('offence','defence'):
            rewards[b,side,tuple(row[side])].append(reward)
            if eb:
                member = int((team=='B') != (side=='defence'))
                call = row[side][:2] if side=='offence' else row[side]
                observations[side].append((teams[index][member], b, tuple(call), reward))
    table = dict(schema='atlas-league/1', games=sorted(ids), snaps=len(calls),
                epv={b:dict(n=len(targets[b]), epv=values[b], net_points=rhs[i])
                     for i,b in enumerate(keys)},
                rewards=[dict(bucket=b,side=side,call=call,n=len(xs),mean=mean(xs),
                              variance=variance(xs) if len(xs)>1 else None)
                         for (b,side,call),xs in sorted(rewards.items())])


    if source_run:
        table.update(schema='atlas-league/2', source_run=str(source_run),
                     pool_weight=POOL, joint=matchups(joint))
    if eb:
        table.update(schema='atlas-league/3', eb={s:empirical_bayes(xs) for s,xs in observations.items()})
    return table


POOL = 5


def matchups(joint):
    """Independent marginal multipliers on exp(reward), then back to points."""
    buckets = defaultdict(list)
    bands = defaultdict(list)
    cells = defaultdict(list)
    for (b,o,d), xs in sorted(joint.items()):
        band = b.rsplit('/',1)[0]
        for key in ((None,None),(o,None),(None,d)):
            buckets[b,key].extend(xs)
            bands[band,key].extend(xs)
        cells[band,o,d].extend(xs)

    def blend(xs, base):
        return (sum(xs)+POOL*base)/(len(xs)+POOL)

    rows = []
    for b in sorted({key[0] for key in joint}):
        band = b.rsplit('/',1)[0]
        population = bands[band,(None,None)]
        band_var = variance(population) if len(population)>1 else 0.
        def marginal(key):
            group = bands[band,key]
            return blend(buckets[b,key], mean(group or population))
        base = marginal((None,None))
        for o in sorted({o for g,o,d in cells if g==band}):
            for d in sorted({d for g,a,d in cells if g==band}):
                xs = joint.get((b,o,d),[])
                n = len(xs)
                independent = marginal((o,None)) + marginal((None,d)) - base
                raw_var = variance(xs) if n>1 else None
                df = max(n-1,0)
                obs_var = (df*(raw_var or 0.)+POOL*band_var)/(df+POOL)
                rows.append(dict(bucket=b,offence=o,defence=d,n=n,
                                 mean=mean(xs) if n else None,variance=raw_var,
                                 independent=independent,prior=blend(xs,independent),
                                 observation_variance=obs_var))
    return rows


def read(folder):
    for path in sorted(folder.glob('*.json.gz')):
        with gzip.open(path,'rt') as f:
            yield json.load(f)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--source-run',help='produce a v2 matchup prior with this source run ID')
    parser.add_argument('--eb', action='store_true', help='include empirical prior weights')
    args = parser.parse_args()
    args.output.write_text(json.dumps(build(read(args.folder),args.source_run,args.eb),indent=2,sort_keys=True)+'\n')
