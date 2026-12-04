"""Run the local launch gates against a single mined game. No production artifact is installed."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import gzip
from pathlib import Path
from shutil import copyfile
import subprocess
import sys

from native.oracle.drill2.fit import fit
from native.oracle.drill2.mine import write_json


def cli(args):
    subprocess.run([sys.executable,'-m','native.oracle.drill2.grade',*map(str,args)],check=True)


def main(directory,lanes,root,reference=None):
    out=directory/'grade'
    root.mkdir(parents=True,exist_ok=True)
    common=[directory,out,'--pilot']
    if reference is not None:
        common += ['--carrier-reference',reference]
    cli([directory,root,'--pilot','--fidelity',20])
    with ProcessPoolExecutor(max_workers=lanes) as pool:
        list(pool.map(cli,[common+['--shards',lanes,'--shard',i] for i in range(lanes)]))
    fit(directory,out,root/'pilot',True)
    grades=sorted(out.glob('*.json.gz'))
    payloads = {p:json.loads(gzip.decompress(p.read_bytes())) for p in grades}
    source = min((p for p in grades if payloads[p]['stage']=='archery'),
                 key=lambda p:(len(payloads[p]['options']),p.name))
    if reference is not None:
        identity = {}
        release = {}
        for path,row in payloads.items():
            if row['stage']=='carrier':
                assert path.read_bytes()==(reference/path.name).read_bytes()
                identity[row['rank']] = sha256(path.read_bytes()).hexdigest()
            else:
                hold = next(o['samples'] for o in row['options'] if not o['cost'])
                pairs = [(a,b) for o in row['options'] if o['cost']
                         for a,b in zip(o['samples'],hold,strict=True)]
                release[row['moment']] = dict(
                    n=len(pairs), released=sum(a['released'] for a,_ in pairs),
                    distinct_returns=sum(a['net']+a['continuation']!=b['net']+b['continuation']
                                         for a,b in pairs))
        ok = all(r['released']*10>=9*r['n'] and r['distinct_returns']>0 for r in release.values())
        write_json(root/'relaunch-gate.json',dict(passed=ok,carrier_sha256=identity,strikes=release))
    rank=source.name.split('.')[0]
    for count in (1,4):
        target=directory/f'proof-{count}'
        base=[directory,target,'--pilot','--only-rank',rank,'--shards',count]
        with ProcessPoolExecutor(max_workers=lanes) as pool:
            list(pool.map(cli,[base+['--shard',i] for i in range(count)]))
        assert source.read_bytes()==(target/source.name).read_bytes()
    write_json(root/'grade-identity.json',dict(rank=rank,lanes=[1,4],
               digest=sha256(source.read_bytes()).hexdigest()))
    for path in grades:
        copyfile(path,root/'pilot'/path.name)
    for path in sorted(out.glob('*.time.json')):
        copyfile(path, root/'pilot'/path.name)
    copyfile(directory/'mine-2001.json',root/'pilot'/'mine-2001.json')


if __name__=='__main__':
    import argparse
    import os
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--output',type=Path,default=Path(__file__).parent/'gates')
    parser.add_argument('--carrier-reference',type=Path)
    parser.add_argument('--lanes',type=int,default=max(1,(os.process_cpu_count() or 1)-1))
    args=parser.parse_args()
    main(args.directory,args.lanes,args.output,args.carrier_reference)
