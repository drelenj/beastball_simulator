"""List the exact unfinished comparisons at closeout without starting a run."""
import argparse
import json
from .run import HERE
from .selection import results
from .gatecheck import verify


def pending():
    games=json.loads((HERE/'schedule.json').read_text())
    raw={p.name.removesuffix('.json.gz') for p in (HERE/'raw').glob('*.json.gz')}
    dev=[g['id'] for g in games if g['split']=='dev']
    wide=[g['id'] for g in games if g['split']=='dev' and g['band']=='wide']
    output=['# Remaining work at the owner’s stop','',
            'All game IDs below use seed 1 unless their ID includes another seed. Team names, orientation, strength and split are frozen in schedule.json. Reuse completed controls.','']
    for a in ('B4','R3'):
        missing=[f'r{i:03d}-s{s}' for i in range(4) for s in (1,2) if f'{a}-r{i:03d}-s{s}' not in raw]
        output.append(f"- D1 {a} — "+(', '.join(missing) if missing else 'complete on all eight games')+'.')
    output+=['- D2 and D3 — archived E1 games omit five-second motion or start geometry for most episodes. Complete event-level historical attribution requires instrumented replays of the affected games. Existing exact witnesses and archive coverage are recorded separately.',
             '', '## D4 parity', '','| Stronger-team arm | Wide DEV games still needed |','|---|---|']
    for a in ('E1','G1','G2','G3','G4','G5','GA'):
        output.append(f'| {a} | '+', '.join(g for g in wide if a+'-'+g not in raw)+' |')
    output+=['','## Candidate decisions','',
             'Complete the current candidate against the then-current best; recompute the decision before starting the next. C6 remains conditional on identifying the amplifier in D4.']
    _, ds=results()
    for d in ds:
        if d['decision']!='NOT RUN':
            continue
        output+=['',f"- {d['candidate']} against {d['reference']}. Complete pairs {d['completed']}/12. Missing candidate games: "+
            ', '.join(g for g in dev if d['arm']+'-'+g not in raw)+'.']
    output+=['','Missing E1 control games: '+', '.join(g for g in dev if 'E1-'+g not in raw)+'.',
             '','## Verification','',
             'Recompute FINAL after any subsequent KEEP. Run the locked 12 DEV and six HOLDOUT games once on FINAL with paired E1 controls, repeat the first DEV seed in a fresh process, and record the Garvian–Ala identity for any new FINAL config.']
    output+=['', 'Repeat the E1 and Archer-only Garvian–Ala checks on the final engine source. Their earlier BLITZ-1 runs are preserved with their actual hashes.']
    gates=verify()['gates']
    output+=['','Historical full-match identity gates still to rerun on this branch: '+
        ', '.join(k for k,v in gates.items() if v.get('status')=='NOT RUN' and k not in ('FINAL_ga','determinism'))+'.',
             '', 'The prior checks and full branch-specific results are listed in gates/summary.json. No trial is queued beyond this checkpoint.']
    return '\n'.join(output)+'\n'


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    path=HERE/'REMAINING.md'
    if args.check:
        assert path.read_text()==pending()
    else:
        path.write_text(pending())
