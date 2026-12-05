"""Collect the RB-3.43c pilot in one or more independent lanes."""
import argparse
import gzip
import json
from pathlib import Path

from native.rulebook.plays import DEFENSE

from .run import run

R2_CASES = (
    ('R-50','BLOCK','MAN','N',28),
    ('S40','VERT','FREE','M',22),
    ('R-opp30','FREE','MAN','M',42),
)


def cases():
    yield from R2_CASES
    yield from (('S40','BLOCK',defense,'N',1) for defense in DEFENSE)
    yield from (('R-opp10','JET',defense,mirror,seed)
                for defense in ('FREE','MAN') for mirror in ('N','M') for seed in range(1,6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--lanes',type=int,default=1)
    parser.add_argument('--lane',type=int,default=0)
    args = parser.parse_args()
    if not 0<=args.lane<args.lanes:
        parser.error('invalid lane')
    args.out.mkdir(parents=True,exist_ok=True)
    for case in list(cases())[args.lane::args.lanes]:
        key = '-'.join(map(str,case))
        row = run(*case)
        if row['snap_violations']:
            raise ValueError((key,row['snap_violations']))
        finished = args.out/(key+'.json.gz')
        tmp = finished.with_suffix('.tmp')
        tmp.write_bytes(gzip.compress(json.dumps(row,sort_keys=True).encode(),mtime=0))
        tmp.replace(finished)
        print(key,flush=True)


if __name__ == '__main__':
    main()
