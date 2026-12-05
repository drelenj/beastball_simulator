import argparse
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import gzip,json

def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))

def report(path):
    groups=defaultdict(Counter)
    block_by_defense=defaultdict(Counter)
    timing=[]
    violations=Counter()
    unique=set()
    for file in sorted(path.rglob('*.json.gz')):
        r=read(file)
        key=tuple(r[k] for k in ('scenario','offense','defense','mirror','seed'))
        if key in unique:
            raise ValueError(f'duplicate {key}')
        unique.add(key)
        timing.append(r['cpu_s'])
        for event in r['snap_violations']:
            violations[event['rule']]+=1
        if r['scenario']=='S40' and r['offense']=='BLOCK':
            for event in r['first_play']['directives']:
                d=event['data']
                if event['event']=='play_directive_decision' and d['job']=='BLOCK' and d.get('snap_flight'):
                    block_by_defense[r['defense']]['offered']+=d['offered']
                    block_by_defense[r['defense']]['chosen']+=d['chosen']
        if r['offense'] != 'JET':continue
        tally=groups[r['defense']]
        tally['drives']+=1
        snap=next((e for e in r['jet'] if e['event']=='jet_snap'),None)
        if snap is None:
            tally['no_snap']+=1
            continue
        events=[e['data']['outcome'] for e in r['jet']
                if e['event']=='jet_shovel' and e['data']['restart_id']==snap['data']['restart_id']]
        tally.update(events)
        terminal=[x for x in events if x!='attempted']
        if not terminal:tally['no_recorded_resolution']+=1
        elif len(terminal)!=1:raise ValueError(f'multiple terminal shovel outcomes {key}')
    return dict(drives=len(unique),mean_cpu_s=mean(timing),
                violations=dict(violations),block_flight=dict(block_by_defense),first_jet=dict(groups))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('path',type=Path)
    args=parser.parse_args()
    print(json.dumps(report(args.path),sort_keys=True,indent=2))
