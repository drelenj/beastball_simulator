"""League soak runner for GitHub Actions or any machine (Claude, 2 Dec 2026).

Same balanced 210-game schedule as the A6 / E1 soaks (100 pairings x seeds 1-2 + Garvian-Ala seeds 1-10), so games
pair one-to-one across builds. Configuration defaults to FINAL4_K10.

  python -m audit.native.soak.run preflight CONFIG
  python -m audit.native.soak.run play CONFIG OUT SHARD SHARDS      # plays games i with i % SHARDS == SHARD
  python -m audit.native.soak.run status CONFIG OUT
"""
import argparse
import gzip, json, random, sys, traceback
from hashlib import sha256
from dataclasses import replace
from pathlib import Path

from native.nbl_roster import DEFAULT_BOOK, HISTORICAL_BOOK_SHA, K10_BOOK_SHA, load_nbl_workbook
from native.oracle.snapshot import Build
from audit.native.blitz1.trial import CATCH_ARMS, FINAL2, config

BOOK = DEFAULT_BOOK
DRILL_ARMS = {'FINAL2_D2': (*FINAL2, 'drill_v2'),
              'FINAL2_D2V': (*FINAL2, 'drill_v2', 'drill_v2_vref')}
REFIT_ARMS = {'FINAL2_D2H': (*FINAL2, 'drill_v2', 'drill_v2_refit', 'drill_v2_hand_units'),
              'FINAL2_D2P': (*FINAL2, 'drill_v2', 'drill_v2_refit', 'drill_v2_vref')}
DRILL_DIR = BOOK.parent.parent / 'drill2'
DRILL_MODEL = Path(__file__).resolve().parents[3] / 'native/oracle/artifacts/drill-v2.json'
CONTACT_SWITCHES = ('sustained_block', 'lane_plays', 'lane_reading', 'quick_game', 'contact_layer')
FINAL3 = (*FINAL2, *CONTACT_SWITCHES)
FINAL4 = (*FINAL3, 'read_handoff')
DEFAULT_CONFIG = 'FINAL4_K10'
DEFAULT_TEAMS = ('Garvian Guardians', 'Ala Apex')
CONFIGS = {'FINAL3': FINAL3, 'FINAL3_K10': FINAL3, 'E1': (), 'FINAL2': FINAL2, 'FINAL2_K10': FINAL2,
           'FINAL3_K10_RH': (*FINAL3, 'read_handoff'),
           'FINAL4': FINAL4, 'FINAL4_K10': FINAL4, 'FINAL4_K10_PC': (*FINAL4, 'play_calls'),
           'FINAL4_K10_ATLAS': (*FINAL4,'play_calls','atlas_adaptive'),
           'FINAL4_K10_PC2': (*FINAL4,'play_calls','playbook2'),
           'FINAL4_K10_ATLAS_EB': (*FINAL4,'play_calls','atlas_adaptive','atlas_eb'),
           'FINAL4_K10_ATLAS_EB_AR': (*FINAL4,'play_calls','atlas_adaptive','atlas_eb','atlas_split'),
           'FINAL4_K10_PC7R': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','playbook22_attacks_v2','read_staging_stride'),
           'FINAL4_K10_PC9': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','playbook22_attacks_v2','read_staging_stride','open_menu','reach_by_ability','throw_speed_search','stride_as_value','ep_currency',),
           'FINAL4_K10_ATLAS_EB8': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','atlas_adaptive','atlas_eb','atlas_eb3','atlas_eb4','atlas_eb5','atlas_eb6','playbook22_attacks_v2','read_staging_stride','open_menu','reach_by_ability','throw_speed_search','stride_as_value','ep_currency',),
           'FINAL4_K10_PC8': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','playbook22_attacks_v2','read_staging_stride','open_menu','reach_by_ability','throw_speed_search','stride_as_value',),
           'FINAL4_K10_ATLAS_EB7': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','atlas_adaptive','atlas_eb','atlas_eb3','atlas_eb4','atlas_eb5','atlas_eb6','playbook22_attacks_v2','read_staging_stride','open_menu','reach_by_ability','throw_speed_search','stride_as_value',),
           'FINAL4_K10_PC7': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','playbook22_attacks_v2'),
           'FINAL4_K10_ATLAS_EB6': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks','atlas_adaptive','atlas_eb','atlas_eb3','atlas_eb4','atlas_eb5','atlas_eb6'),
           'FINAL4_K10_PC6': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','playbook22_attacks'),
           'FINAL4_K10_ATLAS_EB5': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit','atlas_adaptive','atlas_eb','atlas_eb3','atlas_eb4','atlas_eb5'),
           'FINAL4_K10_PC5': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','playbook22','zone_pursuit'),
           'FINAL4_K10_ATLAS_EB4': (*FINAL4,'play_calls','playbook2','playbook3','playbook4','atlas_adaptive','atlas_eb','atlas_eb3','atlas_eb4'),
           'FINAL4_K10_PC4': (*FINAL4,'play_calls','playbook2','playbook3','playbook4'),
           'FINAL4_K10_ATLAS_EB3': (*FINAL4,'play_calls','playbook2','playbook3','atlas_adaptive','atlas_eb','atlas_eb3'),
           'FINAL4_K10_PC3': (*FINAL4,'play_calls','playbook2','playbook3'),
           'FINAL4_K10_ATLAS_EB2': (*FINAL4,'play_calls','playbook2','atlas_adaptive','atlas_eb','atlas_eb2'),
           'FINAL4_K10_ATLAS_AR': (*FINAL4,'play_calls','atlas_adaptive','atlas_split'),
           'FINAL2_K10_CL': FINAL3, **CATCH_ARMS, **DRILL_ARMS, **REFIT_ARMS}
HISTORICAL_PREFLIGHT = {  # Garvian Guardians vs Ala Apex, seed 1
    'E1': ({'A': 89, 'B': 96}, '8145286b995dde65d454364b307051c94f65fba461a984e6818681837932e0c5'),
    'FINAL2': ({'A': 57, 'B': 117}, '06cf5d64f966b8f96843b039a9a6bc4b38ba6a0616d3e4620107488122816c13')}
TRIAL_REFERENCES = BOOK.parent.parent / 'rb341' / 'identities.json'
if TRIAL_REFERENCES.is_file():
    reference = json.loads(TRIAL_REFERENCES.read_text())
    HISTORICAL_PREFLIGHT.update({name: (row['score'], row['trace_hash']) for name in CATCH_ARMS
                      if 'score' in (row := reference.get(name, {}))})
if (DRILL_DIR/'identities.json').is_file():
    reference = json.loads((DRILL_DIR/'identities.json').read_text())
    HISTORICAL_PREFLIGHT.update({name: (reference[name]['score'], reference[name]['trace_hash']) for name in (*DRILL_ARMS, *REFIT_ARMS)
                      if name in reference})

K10_IDENTITIES = BOOK.with_name('identities-k10.json')


def preflight_reference(config_name, book):
    digest = sha256(book.read_bytes()).hexdigest()
    if digest == HISTORICAL_BOOK_SHA:
        historical = HISTORICAL_PREFLIGHT.get(config_name)
        if historical:
            score,trace = historical
            return dict(score=score,trace_hash=trace)
    if digest == K10_BOOK_SHA and config_name in ('FINAL2','FINAL2_K10','FINAL2_K10_CL','FINAL3','FINAL3_K10','FINAL3_K10_RH','FINAL4','FINAL4_K10','FINAL4_K10_PC','FINAL4_K10_ATLAS','FINAL4_K10_ATLAS_AR','FINAL4_K10_PC2','FINAL4_K10_ATLAS_EB','FINAL4_K10_ATLAS_EB_AR','FINAL4_K10_PC3','FINAL4_K10_ATLAS_EB2','FINAL4_K10_PC4','FINAL4_K10_ATLAS_EB3','FINAL4_K10_PC5','FINAL4_K10_ATLAS_EB4','FINAL4_K10_PC7R','FINAL4_K10_PC9','FINAL4_K10_ATLAS_EB8','FINAL4_K10_PC8','FINAL4_K10_ATLAS_EB7','FINAL4_K10_PC7','FINAL4_K10_ATLAS_EB6','FINAL4_K10_PC6','FINAL4_K10_ATLAS_EB5') and K10_IDENTITIES.is_file():
        identities = json.loads(K10_IDENTITIES.read_text())
        name = {'FINAL2':'FINAL2_K10', 'FINAL3':'FINAL3_K10', 'FINAL4':'FINAL4_K10'}.get(config_name,config_name)
        if name in identities:
            return identities[name]
    raise ValueError(f'{config_name} has no Garvian–Ala preflight reference for workbook {digest}')


TEAMS = ('Ala Apex', 'Ala Marauders', 'Ashkara Ignivars', 'Bibi Nupi Barbarians', 'Bryjeer Flame Devils',
         'Dōmyu Dominators', 'Garahviq Immortals', 'Garvian Guardians', 'Güunlekia Serpents', 'G’Yanka Vanagu',
         'Hina’sola Hunters', 'Isu’Kari Sirenwings', 'Kalundu Shockwave', 'Kasuf Bloodravens',
         'Khemara Sunscourge', 'Lykessia Wolverines', 'Mbuya Ïmu Moonhawks', 'Ndomiri Sentinels',
         'Ndumba Specters', 'Nuk’yl Chiefs', 'Priya Arpaqu', 'Ursiria 65ers', 'Wibatu Rangers', 'Xenar Ignite',
         'Yukïma Cowhands', 'Zafiren Tidewings')


def schedule():
    rng = random.Random(20261125)
    pairs, seen = [], set()
    while len(pairs) < 100:
        order = list(TEAMS)
        rng.shuffle(order)
        round_pairs = [tuple(order[i:i + 2]) for i in range(0, len(order), 2)]
        if any(frozenset(p) in seen for p in round_pairs):
            continue
        seen.update(frozenset(p) for p in round_pairs)
        pairs.extend(round_pairs)
    games = [dict(id=f'r{i:03d}-s{s}', teams=[a, b], seed=s) for i, (a, b) in enumerate(pairs[:100]) for s in (1, 2)]
    games += [dict(id=f'ga-s{s:02d}', teams=['Garvian Guardians', 'Ala Apex'], seed=s) for s in range(1, 11)]
    return games


def match_inputs(cfg_name=DEFAULT_CONFIG, teams=DEFAULT_TEAMS, *, book=None):
    rosters = load_nbl_workbook(book or BOOK, teams, technical='explicit')
    cfg = config(rosters, CONFIGS[cfg_name])
    if sha256(Path(book or BOOK).read_bytes()).hexdigest() == HISTORICAL_BOOK_SHA:
        cfg = replace(cfg, neutral_snap_hold=False)
    if cfg_name in DRILL_ARMS:
        pin = (DRILL_DIR/'artifact.sha256').read_text().strip()
        cfg = replace(cfg, drill_values_path=str(DRILL_MODEL), drill_values_sha256=pin)
    if cfg_name in REFIT_ARMS:
        pin = (DRILL_DIR/'artifact-v2b.sha256').read_text().strip()
        cfg = replace(cfg, drill_values_path=str(DRILL_MODEL.with_name('drill-v2b.json')),
                      drill_values_sha256=pin)
    return cfg, rosters


def play(cfg_name=DEFAULT_CONFIG, teams=DEFAULT_TEAMS, seed=1, *, book=None):
    cfg, rosters = match_inputs(cfg_name, teams, book=book)
    driver = Build(seed, cfg, rosters).create(record=False)
    driver.enable_stats()
    driver.play(None)
    r = driver.result()
    keep = ('status', 'invariants', 'score', 'trace_hash', 'state_hash', 'config_digest', 'box_score', 'events',
            'boundary', 'passes', 'keeper', 'unset', 'diagnosis', 'cpu_s', 'steps', 'run_by_runs',
            'mesh_runs', 'read_gives', 'run_call_events', 'called_forecasts', 'run_ball_status', 'play_calls')
    row = {k: r[k] for k in keep if k in r}
    if 'read_handoff' in cfg.rb333:
        from audit.native.rh48 import evidence

        row['read_handoff'] = evidence.collect(driver.port.m.e.log)
    return row


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--book',type=Path,default=BOOK)
    parser.add_argument('--game', action='append', help='play only a selected schedule ID, repeat to select more')
    parser.add_argument('command',choices=('preflight','play','status','summary'))
    parser.add_argument('arguments',nargs='*',metavar='[CONFIG] [OUT] [SHARD SHARDS]')
    args = parser.parse_intermixed_args(argv)
    cmd = args.command
    required = {'preflight':0,'play':3,'status':1,'summary':1}[cmd]
    if len(args.arguments) == required+1:
        cfg_name, *positionals = args.arguments
    elif len(args.arguments) == required:
        cfg_name, positionals = DEFAULT_CONFIG, args.arguments
    else:
        parser.error(f'wrong number of arguments for {cmd}')
    if cfg_name not in CONFIGS:
        parser.error(f'unknown config {cfg_name}; choose from {sorted(CONFIGS)}')
    if cmd == 'preflight':
        try:
            reference = preflight_reference(cfg_name,args.book)
        except ValueError as exc:
            parser.error(str(exc))
        row = play(cfg_name, DEFAULT_TEAMS, 1, book=args.book)
        ok = row['status']=='final' and row['invariants']=='passed' and all(row[k]==v for k,v in reference.items()
                 if k in ('score','trace_hash','state_hash','config_digest'))
        print('PREFLIGHT', 'PASS' if ok else 'FAIL', row['score'], row['trace_hash'], row['config_digest'], flush=True)
        return 0 if ok else 1
    out = Path(positionals[0])
    if cmd == 'summary':
        from .summary import summarize
        print(json.dumps(summarize(out/'games',cfg_name),sort_keys=True))
        return 0
    games_dir = out / 'games'; games_dir.mkdir(parents=True, exist_ok=True)
    games = schedule()
    if args.game:
        if cmd != 'play' or set(args.game) - {g['id'] for g in games}:
            parser.error('--game requires play and a known schedule ID')
        games = [g for g in games if g['id'] in args.game]
    (out / 'schedule.json').write_text(json.dumps(games, ensure_ascii=False, indent=1) + '\n')
    if cmd == 'play':
        workbook_sha = sha256(args.book.read_bytes()).hexdigest()
        shard, shards = int(positionals[1]), int(positionals[2])
        for i, g in enumerate(games):
            if i % shards != shard:
                continue
            path = games_dir / f"{g['id']}.json.gz"
            if path.exists() or path.with_suffix('.failed').exists():
                continue
            try:
                row = play(cfg_name, g['teams'], g['seed'], book=args.book)
                row.update(game_id=g['id'], teams=g['teams'], seed=g['seed'], config=cfg_name, workbook_sha256=workbook_sha)
                tmp = path.with_suffix('.tmp')
                tmp.write_bytes(gzip.compress(json.dumps(row, ensure_ascii=False).encode(), mtime=0)); tmp.replace(path)
                print(g['id'], row['score'], row['status'], round(row.get('cpu_s', 0), 1), flush=True)
            except Exception:
                path.with_suffix('.failed').write_text(traceback.format_exc())
                print(g['id'], 'FAILED', flush=True)
        return 0
    if cmd == 'status':
        done = sum((games_dir / f"{g['id']}.json.gz").exists() for g in games)
        failed = sum((games_dir / f"{g['id']}.failed").exists() for g in games)
        missing = [g['id'] for g in games if not (games_dir / f"{g['id']}.json.gz").exists()
                   and not (games_dir / f"{g['id']}.failed").exists()]
        print(f'finished {done}  failed {failed}  missing {len(missing)}')
        if missing: print('missing:', ' '.join(missing))
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
