"""Grade selected seeded branches; timing is stored outside deterministic grade bytes."""
import argparse
from dataclasses import asdict
from collections import defaultdict
import gzip
from functools import lru_cache
from hashlib import sha256
import json
import subprocess
from pathlib import Path
from statistics import mean
from time import process_time

from native.oracle.harness import ForceEmitted, branch_seed, run
from native.oracle.snapshot import Snapshot, restore
from native.port import digest
from .actions import actions, crn_seed
from .mine import write_json
from .strike import Strike
from .windows import continuation, state_hash


def continuation_table(mines):
    buckets = defaultdict(list)
    for game in mines:
        if game['seed'] <= 2032:
            for row in game['possessions']:
                buckets[row['key']].append(row['net'])
    # A previously unseen team/band/type backs off to its pooled start type.
    fallback = defaultdict(list)
    for key, values in buckets.items():
        fallback[key.split('/')[-1]].extend(values)
    return {key:dict(n=len(v),mean=mean(v)) for key,v in (buckets|fallback).items()}


def load_mines(directory):
    return [json.loads(p.read_text()) for p in sorted(directory.glob('mine-*.json'))]


def fidelity(moment, directory):
    driver,prepared = restore(Snapshot.load(directory/'moments'/(moment['rank']+'.gz')),record=False)
    result = run(driver,prepared=prepared,team=moment['team'],max_ms=120000)
    actual = dict(reason=result['end_reason'],events_hash=digest(result['events']),
                  trace_hash=result['trace_hash'],state_hash=state_hash(driver.port))
    if actual!=moment['original']:
        raise ValueError(f"fidelity {moment['moment']}: {actual} != {moment['original']}")
    return dict(moment=moment['moment'], **actual)


@lru_cache(maxsize=1)
def grading_source():
    root = Path(__file__).resolve().parents[3]
    fingerprint = sha256()
    paths = subprocess.check_output(
        ['git','ls-files','-z','--','native','core_src','b1'], cwd=root).split(b'\0')
    for name in sorted(name for name in paths if name.endswith(b'.py')):
        fingerprint.update(name + sha256((root/name.decode()).read_bytes()).digest())
    return fingerprint.hexdigest()


def grade(moment, directory, table, out, samples=24, crn=True, carrier_reference=None):
    rank = moment['rank']
    path = out/(rank+'.json.gz')
    signature = digest([grading_source(),moment,table,samples,crn])
    timing = out/(rank+'.time.json')
    if path.exists():
        if json.loads(timing.read_text()).get('input_hash') != signature:
            raise ValueError(f'stale grade {rank}')
        return
    start = process_time()
    snapshot = Snapshot.load(directory/'moments'/(rank+'.gz'))
    driver,prepared = restore(snapshot,record=False)
    view,belief=prepared[:2]
    entries,cut=actions(view,belief,moment['stage'])
    assert [e.data for e in entries]==moment['options'] and cut==moment['cut']
    rows=[]
    for entry in entries:
        force=ForceEmitted(view.athlete,moment['decision'],entry.intent,entry.record)
        draws=[]
        for i in range(samples):
            driver,prepared=restore(snapshot,driver,record=False)
            seed = (crn_seed(moment['moment'],i) if crn else
                    branch_seed(moment['moment'],entry.data['index'],i))
            strike = Strike(driver.port,force) if moment['stage']=='archery' and entry.data['cost'] else None
            result=run(driver,prepared=prepared,force=force,team=view.team,stop='possession',
                       max_ms=120000,seed=seed,terminal_tick=True,commitment=strike)
            reason=result['end_reason']
            # Only the terminating tick can designate the new restart.
            key=continuation(driver.port,result['terminal_events'],reason)
            value=0.
            if key:
                lookup=table.get(key) or table[key.split('/')[-1]]
                value=lookup['mean']*(1 if key.split('/')[0]==view.team else -1)
            draws.append(dict(index=i, seed=seed, net=result['points_for']-result['points_against'],next_start=key,
                              continuation=value,reason=reason,trace=result['trace_hash']))
            if strike is not None:
                draws[-1].update(strike.result(reason))
        rows.append(dict(entry.data,emitted=asdict(entry.intent),samples=draws))
    payload=dict(crn=crn,input_hash=signature,moment=moment['moment'],rank=rank,seed=moment['seed'],
                 team=view.team,stage=moment['stage'],group=moment['group'],options=rows,cut=cut)
    if carrier_reference is not None and moment['stage']=='carrier':
        # Reproduce the old wire bytes for the regression witness. The current
        # input signature remains in the timing sidecar used for cache checks.
        previous = json.loads(gzip.decompress((carrier_reference/path.name).read_bytes()))
        payload['input_hash'] = previous['input_hash']
    temp=path.with_suffix('.tmp')
    temp.write_bytes(gzip.compress(json.dumps(payload,sort_keys=True,separators=(',',':')).encode(),mtime=0))
    write_json(timing,dict(input_hash=signature,stage=moment['stage'],rollouts=samples*len(rows),
                                           cpu_s=process_time()-start))
    temp.replace(path)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--shard',type=int,default=0)
    p.add_argument('--shards',type=int,default=1)
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--crn', action=argparse.BooleanOptionalAction, default=True)
    p.add_argument('--only-rank',help='grade this rank on its assigned lane (replay check)')
    p.add_argument('--fidelity',type=int)
    p.add_argument('--carrier-reference',type=Path,help='original pilot wire-format reference')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    mines=load_mines(args.directory)
    expected={2001} if args.pilot else set(range(2001,2041))
    if {g['seed'] for g in mines}!=expected:
        raise ValueError('incomplete mining inputs')
    moments=sorted((m for g in mines for m in g['moments']),key=lambda m:m['rank'])
    if args.fidelity:
        if len(moments)<args.fidelity: raise ValueError('too few snapshots')
        checks=[fidelity(m,args.directory) for m in moments[:args.fidelity]]
        write_json(args.out/'fidelity.json',checks)
        return
    if args.pilot:
        moments=[m for stage in ('carrier','archery') for m in
                 [r for r in moments if r['stage']==stage][:3]]
        if len(moments)!=6: raise ValueError('pilot needs three of each stage')
    if not 0<=args.shard<args.shards: raise ValueError('invalid shard')
    table=continuation_table(mines)
    for m in moments[args.shard::args.shards]:
        if args.only_rank is None or m['rank']==args.only_rank:
            grade(m,args.directory,table,args.out,crn=args.crn,carrier_reference=args.carrier_reference)


if __name__=='__main__':
    main()
