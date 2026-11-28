"""One fresh interpreter per game; write a complete atomic result with both named boxes."""
import argparse
import gzip
import json
import subprocess
from pathlib import Path

from audit.native.rb333 import match
from .witness import Witness

HERE = Path(__file__).parent
from .archive import REFS
SCHEDULE = REFS['E1'] + ':audit/native/e1soak/schedule.json'


def run(arm, game, book, limit=None):
    match.PAIRS=(tuple(game['teams']),)
    witnesses=[]
    create=match.Build.create
    def observed(build, *args, **kwargs):
        driver=create(build,*args,**kwargs)
        witnesses.append(Witness(driver))
        return driver
    match.Build.create=observed
    try:
        row=match.run(arm,game['seed'],book,diagnostics=False,max_steps=limit)
    finally:
        match.Build.create=create
    return dict(row, teams=game['teams'], game_id=game['id'], blitz=witnesses[0].result)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('arm')
    parser.add_argument('game')
    parser.add_argument('book',type=Path)
    parser.add_argument('--steps',type=int)
    args=parser.parse_args()
    games=json.loads(subprocess.check_output(['git','show',SCHEDULE]))
    games += json.loads((HERE/'schedule.json').read_text()) if (HERE/'schedule.json').exists() else []
    game=next(g for g in games if g['id']==args.game)
    path=HERE/'raw'/f'{args.arm}-{args.game}.json.gz'
    if args.steps:
        path=Path('/tmp')/f'blitz-scenario-{args.arm}-{args.game}.json.gz'
    if path.exists() and not args.steps:
        return
    row=run(args.arm,game,args.book,args.steps)
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(json.dumps(row,ensure_ascii=False).encode(),mtime=0))
    tmp.replace(path)
    print(args.arm,args.game,row['score'],row['trace_hash'],flush=True)


if __name__=='__main__':
    main()
