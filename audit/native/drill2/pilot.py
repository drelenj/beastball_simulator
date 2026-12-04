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


def main(directory,lanes):
    root=Path(__file__).parent/'gates'
    out=directory/'grade'
    common=[directory,out,'--pilot']
    cli([directory,root,'--pilot','--fidelity',20])
    with ProcessPoolExecutor(max_workers=lanes) as pool:
        list(pool.map(cli,[common+['--shards',lanes,'--shard',i] for i in range(lanes)]))
    fit(directory,out,root/'pilot',True)
    grades=sorted(out.glob('*.json.gz'))
    source=min(grades,key=lambda p:(len(json.loads(gzip.decompress(p.read_bytes()))['options']),p.name))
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
    import os
    main(Path(sys.argv[1]), max(1,(os.process_cpu_count() or 1)-1))
