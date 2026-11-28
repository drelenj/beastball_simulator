"""Fingerprint the exact Garvian–Ala configs without starting a simulation."""
import argparse
import json
from pathlib import Path

from native.nbl_roster import load_nbl_workbook
from .run import HERE
from .trial import ARCHER, CANDIDATES, config


def records(book):
    teams = ['Garvian Guardians', 'Ala Apex']
    rosters = load_nbl_workbook(book, teams, technical='explicit')
    switches = {'E1': (), 'ARCHERY': ARCHER, 'ARCHERY+C4': (*ARCHER, CANDIDATES['C4'])}
    kept_path = HERE / 'kept.json'
    if kept_path.exists():
        kept = json.loads(kept_path.read_text())
        switches['+'.join(['ARCHERY', *kept])] = (*ARCHER, *(CANDIDATES[k] for k in kept))
    result = {}
    for arm, flags in switches.items():
        cfg = config(rosters, flags)
        result[arm] = {'config': cfg.record(), 'digest': cfg.digest, 'teams': teams}
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('book', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = json.dumps(records(args.book), indent=2, sort_keys=False, ensure_ascii=False) + '\n'
    path = HERE / 'profiles.json'
    if args.check:
        assert path.read_text() == data, path
    else:
        path.write_text(data)
