"""Resume a deterministic shard of the FINAL2 Keeper morphology sweep."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import process_time
import traceback

from audit.native.blitz1.witness import adjudicate_shots
from audit.native.lab43.median import build as median_build
from native.oracle.snapshot import Build

HEIGHTS = ('2.28','2.45','2.60','2.75','2.90','3.05','3.20','3.35','3.50','3.6576')
BODY = ('height_m','mass_kg','reach_m','standing_reach_m')
MEDIAN_HEIGHT = 3.048
ORDERS = (('MED-A','MED-B'), ('MED-B','MED-A'))


def with_keeper_height(athlete, height):
    if athlete.role != 'keeper':
        return athlete
    values = dict(athlete.values)
    factor = height / round(values['height_m'],4)
    for key in BODY[1:]:
        values[key] *= factor
    values['height_m'] = height
    return replace(athlete,values=tuple(sorted(values.items())))


def sweep_build(height, seed, order, *, book=None):
    if not 1.4 <= height <= 3.6576:
        raise ValueError('Keeper height is outside the native body range')
    base = median_build(seed,book=book)
    rosters = {}
    for side,club in zip('AB',ORDERS[order],strict=True):
        template = base.rosters['A' if club=='MED-A' else 'B']
        # Keep club identities stable under reversal. The native engine
        # prefixes the side separately when it creates its player IDs.
        athletes = tuple(replace(with_keeper_height(a,height),source_id=f'{club}-{a.source_id}')
                         for a in template.athletes)
        roster = replace(template,team=side,athletes=athletes,display_team=club)
        payload = json.dumps(roster.record(),sort_keys=True,separators=(',',':')).encode()
        rosters[side] = replace(roster,digest=sha256(payload).hexdigest())
    return Build(seed,replace(base.config,roster_digests=tuple(rosters[side].digest for side in 'AB')),rosters)


def schedule(pilot=False):
    for height in (('2.28','3.20') if pilot else HEIGHTS):
        for seed in range(1,3 if pilot else 21):
            for order in range(2):
                yield height,seed,order


def key(row):
    height,seed,order = row
    return f'h{height}-s{seed:02d}-o{order}'


def witness_shots(driver):
    state, engine = driver.port.m.s,driver.port.m.e
    shots = []
    original = engine.emit

    def emit(event,rule,**data):
        event_id = original(event,rule,**data)
        if event=='release' and data.get('kind')=='shot':
            team = state.players[data['player']].team
            shots.append(dict(id=event_id, shooter=data['player'], goal_x=state.attack_goal(team)))
        return event_id

    engine.emit = emit
    return shots


def play(height,seed,order,*,book=None):
    start = process_time()
    build = sweep_build(float(height),seed,order,book=book)
    driver = build.create(record=False)
    assert all(slot is None for slot in driver.port.tactics.values())
    driver.enable_stats()
    shots = witness_shots(driver)
    driver.play()
    result = driver.result()
    if result['status'] != 'final' or result['invariants'] != 'passed':
        raise ValueError(f'unfinished match {key((height,seed,order))}')
    state,engine = driver.port.m.s,driver.port.m.e
    releases = {r['id']:r for r in engine.log if r['event']=='release'}
    for shot in shots:
        release = releases[shot['id']]
        shot['keeper'] = driver.stats_ledger.keeper[release['t_ms'],shot['shooter']]
    adjudicate_shots(engine.log,shots,build.config,state.ball.radius)
    target_counts = Counter(shot['keeper'] for shot in shots if shot['on_target'])
    target_saves = Counter(shot['keeper'] for shot in shots if shot['save'])
    box = result['box_score']
    keepers = [{k:r[k] for k in ('player','team','team_name','starter','minutes','shots_faced','saves',
                                 'goals_against_by_band')} |
               dict(on_target=target_counts[r['player']],on_target_event_saves=target_saves[r['player']])
               for r in box['players'] if r['role']=='keeper']
    teams = [{k:r[k] for k in ('team','team_name','points','shot_attempts_by_band','possessions',
                               'possessions_ending_in_attempt')} for r in box['teams']]
    return dict(height=height,seed=seed,order=order,clubs=ORDERS[order],keepers=keepers,teams=teams,
                shots=shots,unassigned_shots=sum(s['keeper'] is None for s in shots),
                roster_digests={side:roster.digest for side,roster in build.rosters.items()},
                cpu_s=process_time()-start, **{k:result[k] for k in
                      ('score','trace_hash','state_hash','config_digest','steps','status','invariants')})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--shards',type=int,default=1)
    parser.add_argument('--shard',type=int,default=0)
    parser.add_argument('--book',type=Path)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--only',help='one scheduled match ID')
    args = parser.parse_args()
    if not 0<=args.shard<args.shards:
        parser.error('invalid shard index')
    args.out.mkdir(parents=True,exist_ok=True)
    failed = False
    shard = list(schedule(args.pilot))[args.shard::args.shards]
    # Native creates an isolated engine package per match. Retire its
    # process after collection to bound memory on four-lane runners.
    with ProcessPoolExecutor(max_workers=1,max_tasks_per_child=1) as worker:
        for row in shard:
            match = key(row)
            if args.only and match != args.only:
                continue
            output = args.out/(match+'.json.gz')
            if output.exists():
                continue
            error = args.out/(match+'.failed')
            try:
                result = worker.submit(play,*row,book=args.book).result()
                data = json.dumps(result,sort_keys=True,allow_nan=False).encode()
                temp = output.with_suffix('.tmp')
                temp.write_bytes(gzip.compress(data,mtime=0))
                temp.replace(output)
            except Exception:
                error.write_text(traceback.format_exc())
                failed = True
                print(match,'failed',flush=True)
                continue
            error.unlink(missing_ok=True)
            print(match,'finished',flush=True)
    raise SystemExit(failed)


if __name__=='__main__':
    main()
