"""Validate fresh runs against the immutable parent fixtures. Report the missing gates."""
import argparse
import gzip
import json
from pathlib import Path
from .run import HERE
from .archive import REFS


PARENT='939606cc4ad44326e3be5a5cf0e5c6d48ed5143c'
KEYS=('score','trace_hash','state_hash','config_digest')
SNAPSHOTS={'RB332':'RB332-1','A6':'A6-1','B4':'B4-1','T3':'T3-1','R3':'E0-0-1','E1':'E1-0-1'}


def fixture(path):
    import subprocess
    raw=subprocess.check_output(['git','show',f'{PARENT}:{path}'])
    return json.loads(gzip.decompress(raw) if path.endswith('.gz') else raw)


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes())


def verify():
    import platform
    from subprocess import check_output
    expected=fixture('audit/native/rb332/evidence/identity.json')
    statuses={}
    for mode in ('compatibility','core','R1','PLANNED',*SNAPSHOTS):
        path=HERE/'gates'/f'{mode}.json'
        if not path.exists():
            path=HERE/'raw'/f'{mode}-ga-s01.json.gz'
        if not path.exists():
            statuses[mode]={'status':'NOT RUN'}
            continue
        record=read(path)
        if mode not in SNAPSHOTS:
            record=record[mode]
            ref=expected[mode]
        else:
            ref=fixture('audit/native/rb339/evidence/'+SNAPSHOTS[mode]+'.json.gz')
        actual={k:record[k] for k in KEYS}
        statuses[mode]={'status':'PASS' if all(actual[k]==ref[k] for k in KEYS) else 'FAIL',**actual}
    first=HERE/'raw'/'FINAL-dev-tight-1.json.gz'
    second=HERE/'raw'/'REPEAT-dev-tight-1.json.gz'
    statuses['determinism']={'status':'NOT RUN'}
    if first.exists() and second.exists():
        a,b=read(first),read(second)
        statuses['determinism']={'status':'PASS' if all(a[k]==b[k] for k in KEYS) else 'FAIL',
                                 **{k:a[k] for k in KEYS}}
    final=HERE/'raw'/'FINAL-ga-s01.json.gz'
    # The independent Archer-only integration run is the exact FINAL config
    # when the completed decision ledger keeps no additional candidate.
    alternate=HERE/'raw'/'ARCHERY-ga-s01.json.gz'
    if not final.exists() and alternate.exists() and (HERE/'kept.json').exists():
        fresh=read(alternate)
        kept=read(HERE/'kept.json')
        if not kept and fresh['config_digest']==read(HERE/'profiles.json')['ARCHERY']['digest']:
            final=alternate
    if final.exists():
        fresh=read(final)
        assert fresh['status']=='final' and fresh['invariants']=='passed' and fresh['restart_completion_ratio']==1.
        statuses['FINAL_ga']={**{k:fresh[k] for k in KEYS},'source':final.name}
    else:
        statuses['FINAL_ga']={'status':'NOT RUN'}
    old=HERE/'gates'/'legacy.txt'
    statuses['legacy']={'status':'NOT RUN'}
    if old.exists():
        ref=check_output(['git','show',f'{PARENT}:native/evidence/rb3-reach/legacy-hashes.txt'])
        statuses['legacy']={'status':'PASS' if old.read_bytes()==ref else 'FAIL','rows':len(old.read_text().splitlines())}
    suite=HERE/'gates'/'pytest.txt'
    statuses['suite']={'status':'NOT RUN'}
    if suite.exists():
        last=suite.read_text().splitlines()[-1:]
        if last and ' passed' in last[0] and ' failed' not in last[0] and 'interrupted' not in last[0]:
            statuses['suite']={'status':'PASS','last_line':last[0]}
        elif last:
            statuses['suite']={'status':'INCOMPLETE','last_line':last[0]}
    return {'python':platform.python_version(),'parent':PARENT,'reference_archives':REFS,'gates':statuses}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    result=verify()
    text=json.dumps(result,indent=2)+'\n'
    dest=HERE/'gates'/'summary.json'
    if args.check:
        assert dest.read_text()==text
    else:
        dest.write_text(text)
    if any(v.get('status')=='FAIL' for v in result['gates'].values()):
        raise SystemExit('Replay mismatch; see '+str(dest))
