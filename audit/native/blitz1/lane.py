"""Consume one manifest lane, one fresh interpreter at a time, leaving partial games uncredited."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import subprocess
import sys
from .run import HERE


def run(manifest, lane, book, latest_start=None):
    queue=json.loads(manifest.read_text())
    if lane not in (0,1):
        raise ValueError('only two lanes')
    # Keep locks out of the evidence tree. A terminated process releases its lock.
    lock=Path('/tmp')/f'beastball-blitz1-{lane}.lock'
    with lock.open('a') as guard:
        fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for task in queue:
            if task['lane']!=lane:continue
            if latest_start is not None and datetime.now(timezone.utc)>=latest_start:
                print('TIME LIMIT: no new game',flush=True)
                break
            arm,gid=task['arm'],task['id']
            full=HERE/'raw'/f'{arm}-{gid}.json.gz'
            if full.exists():continue
            print('START',datetime.now(timezone.utc).isoformat(),arm,gid,flush=True)
            cmd=[sys.executable,'-m','audit.native.blitz1.trial',arm,gid,str(book)]
            proc=subprocess.run(cmd)
            if proc.returncode:
                raise SystemExit(f'{arm} {gid} failed with exit {proc.returncode}')
            if not full.exists():
                raise RuntimeError(f'{full} missing after successful process')
            print('FINISHED',datetime.now(timezone.utc).isoformat(),arm,gid,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('manifest',type=Path)
    p.add_argument('lane',type=int)
    p.add_argument('book',type=Path)
    p.add_argument('--latest-start',type=datetime.fromisoformat)
    a=p.parse_args()
    run(a.manifest,a.lane,a.book,a.latest_start)

