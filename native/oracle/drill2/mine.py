"""Hash-rank real FINAL2 decisions. The second pass captures only retained turns."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
from time import process_time

from audit.native.soak.run import CONFIGS, config, schedule
from native.nbl_roster import HISTORICAL_BOOK as BOOK
from native import cognition
from native.nbl_roster import load_nbl_workbook
from native.oracle.mine import features
from native.oracle.snapshot import Build

QUOTAS = {f'carrier/{band}/{context}': quota
          for band, quota in [('under20', 8), ('20to40', 6)]
          for context in ('open', 'pressured')}
QUOTAS.update({'archery/carrier': 10, 'archery/offball': 10})
BOOK_SHA = '47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba'


def write_json(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n')
    tmp.replace(path)


def make_build(seed):
    if not 2001 <= seed <= 2040 or sha256(BOOK.read_bytes()).hexdigest() != BOOK_SHA:
        raise ValueError('unexpected mining seed or roster digest')
    teams = schedule()[2 * (seed - 2001)]['teams']
    rosters = load_nbl_workbook(BOOK, teams, technical='explicit')
    return Build(seed, config(rosters, CONFIGS['FINAL2']), rosters), teams


def select_moments(seed, directory):
    build, teams = make_build(seed)
    driver = build.create(record=False)
    kept = {group: [] for group in QUOTAS}
    counts = Counter()
    from .possessions import PossessionLog
    possession_log = PossessionLog(driver.port)
    possession_log.sample(driver.port.m.e.log)
    start = process_time()

    def select(view, belief, remaining):
        intent, record = cognition.decide(view, belief)
        menus = {menu['stage']: menu for menu in record.get('core_menus', ())}
        if 'carrier' in menus and hypot(100-view.own_goal_x-view.x, 50-view.y) < 40:
            group, _ = features(view, belief, (), 'carrier')
            stage = 'carrier'
        elif (view.role == 'archer' and view.pending_kind != 'draw_release' and
              'archery' in menus and driver.port.m.e.possession.pp == driver.port.m.s.other(view.team) and
              view.signals.passive_team != view.team and
              view.archery_budget.remaining(view.team)[0] > 0 and
              ('disruption' in menus or 'suppression' in menus)):
            group = 'archery/carrier' if 'disruption' in menus else 'archery/offball'
            stage = 'archery'
        else:
            return intent, record
        ident = f'{seed}/{intent.decision_id}/{stage}'
        rank = sha256(ident.encode()).hexdigest()
        counts[group] += 1
        bucket = kept[group]
        if len(bucket) < QUOTAS[group] or rank < bucket[-1]['rank']:
            bucket.append(dict(moment=ident, rank=rank, seed=seed, team=view.team, stage=stage,
                               actor=view.athlete, decision=intent.decision_id, group=group, step=driver.steps))
            bucket.sort(key=lambda m: m['rank'])
            del bucket[QUOTAS[group]:]
        return intent, record

    while not driver.final:
        offset = len(driver.port.m.e.log)
        driver.advance(select)
        possession_log.sample(driver.port.m.e.log[offset:])
    possession_log.finish()
    possession_log.verify()
    result = driver.result()
    output = dict(seed=seed, teams=teams, split='train' if seed<=2032 else 'holdout',
                  cpu_s=process_time()-start, counts=counts, possessions=possession_log.rows,
                  moments=sorted((m for group in kept.values() for m in group), key=lambda m:m['rank']),
                  **{k:result[k] for k in ('steps','trace_hash','state_hash','score','config_digest')})
    write_json(directory/f'selection-{seed}.json', output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', type=int)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--selection-only', action='store_true')
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    path = args.directory/f'selection-{args.seed}.json'
    data = json.loads(path.read_text()) if path.exists() else select_moments(args.seed, args.directory)
    if not args.selection_only:
        from .windows import capture_game
        capture_game(data, args.directory)


if __name__ == '__main__':
    main()
