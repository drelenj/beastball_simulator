"""Run the paired RB-3.46 contact lab with resumable deterministic shards."""
import argparse
import gzip
import json
from pathlib import Path
import os
import traceback

from audit.native.lab43 import run as lab
from audit.native.soak.run import CONTACT_SWITCHES
from native.rulebook.plays import DEFENSE, OFFENSE

SWITCHES = {'OLD': (), 'NEW': CONTACT_SWITCHES}
NEW_OFFENSE = ('LANE_IS','LANE_OS','QUICK')


def schedule(pilot=False):
    scenarios = ('R-50','R-opp10') if pilot else lab.SCENARIOS
    for scenario in scenarios:
        for arm in [a for a in SWITCHES if a in os.environ.get('LAB_ARMS','OLD,NEW').split(',')]:
            offense_set = OFFENSE + (NEW_OFFENSE if arm=='NEW' else ())
            if scenario=='R-opp10':
                offense_set += ('JET',)
            for offense in offense_set:
                for defense in DEFENSE if lab.SCENARIOS[scenario]<80 else DEFENSE[:2]:
                    for mirror in lab.MIRRORS:
                        for seed in range(1,3 if pilot else 51):
                            yield scenario,arm,offense,defense,mirror,seed


def run(scenario,arm,offense,defense,mirror,seed,*,book=None):
    from .contact import ContactObserver
    return dict(arm=arm,**lab.run(scenario,offense,defense,mirror,seed,book=book,
                                 switches=SWITCHES[arm],observer=ContactObserver()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--shards',type=int,default=1)
    parser.add_argument('--shard',type=int,default=0)
    parser.add_argument('--book',type=Path)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    if not 0<=args.shard<args.shards:
        parser.error('invalid shard index')
    args.out.mkdir(parents=True,exist_ok=True)
    failed = False
    for item in list(schedule(args.pilot))[args.shard::args.shards]:
        name = '-'.join(map(str,item))
        path = args.out/(name+'.json.gz')
        if path.exists():
            continue
        failure = args.out/(name+'.failed')
        try:
            result = run(*item,book=args.book)
            tmp = path.with_suffix('.tmp')
            tmp.write_bytes(gzip.compress(json.dumps(result,sort_keys=True).encode(),mtime=0))
            tmp.replace(path)
        except Exception:
            failure.write_text(traceback.format_exc())
            failed = True
            print(name,'failed',flush=True)
            continue
        failure.unlink(missing_ok=True)
        print(name,result['drive']['end_reason'],flush=True)
    raise SystemExit(failed)


if __name__=='__main__':
    main()
