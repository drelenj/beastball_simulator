"""Lean match runner for paired trials. Named ledgers and observer output use the normal driver."""
import gzip
import hashlib
import subprocess
import io
import json
import platform
import sys
from pathlib import Path
from time import process_time

from native.blitz_archery import SWITCHES as ARCHER
from native.nbl_roster import load_nbl_workbook
from native.oracle.snapshot import Build
from native.rulebook.config import RulebookConfigV3
from native.rulebook.stats_ledger import write_csv
from audit.native.rb333 import match
from .parity import intervene
from .witness import Witness, adjudicate_shots
from .run import HERE

CANDIDATES={'C1':'blitz_turn_radius','C2':'blitz_boundary_segments','C3':'blitz_release_course','C4':'blitz_stretch_crossing','C5':'blitz_recovery_aim'}


FINAL2 = (*ARCHER, CANDIDATES['C4'], CANDIDATES['C5'])


def config(rosters, switches=()):
    # Construct exactly the named E1 record, including its original switch ordering.
    flags=[flag for rung in match.STAGES for flag in rung]
    flags[flags.index('carry_seven')]='carry_value'
    flags.extend(flag for rung in match.TURNOVER_STAGES for flag in rung if flag!='keeper_plant')
    flags+=['boundary_cross_y','endline_held_ball','active_reflex_observers','universal_set_speed',
            'universal_unset','edge_control']
    return RulebookConfigV3(roster_digests=tuple(rosters[t].digest for t in 'AB'),
        rb322_technical_source='explicit',individuation='individuation/2',fatigue_rotation=True,
        rotation_rhythm='PLANNED',planned_rate_scale=match.TRIAL_SCALE,rb332_pass_clearance=True,
        rb332_boundary_guard=True,rb332_fresh_takedown=True,rb332_carry_finish=True,
        rb333=tuple(flags)+tuple(switches),tackles_per_possession=3,traction_scale=1.,archer_cycle=True,
        archer_budget='period')


def play(game,book,arm,switches,limit=None):
    rosters=load_nbl_workbook(book,game['teams'],technical='explicit')
    cfg=config(rosters,switches)
    started=process_time()
    driver=Build(game['seed'],cfg,rosters).create(record=False)
    driver.enable_stats()
    witness=Witness(driver)
    driver.play(limit)
    result=driver.result()
    log=driver.port.m.e.log
    adjudicate_shots(log,witness.result['shots'],cfg,driver.port.m.s.ball.radius)
    witness.result['impacts']=[r['data'] for r in log if r['event']=='arrow_outcome']
    csv=io.StringIO()
    write_csv(result['box_score'],csv)
    return dict(arm=arm,**game,cpu_s=process_time()-started,python=platform.python_version(),config=cfg.record(),
                **{k:result[k] for k in ('status','invariants','restart_completion_ratio','score','trace_hash','state_hash','config_digest')},
                events=result['engine_events'],blitz=witness.result,box=result['box_score'],box_csv=csv.getvalue())


def main():
    arm,game_id,source,*etc=sys.argv[1:]
    schedule=json.loads((HERE/'schedule.json').read_text())
    if game_id=='ga-s01':
        game=dict(id=game_id,teams=['Garvian Guardians','Ala Apex'],seed=1)
    elif game_id.startswith('r0'):
        from .run import SCHEDULE
        game=next(g for g in json.loads(subprocess.check_output(['git','show',SCHEDULE])) if g['id']==game_id)
    else:
        game=next(g for g in schedule if g['id']==game_id)
    limit=int(etc[0]) if etc else None
    path=(Path('/tmp') if limit else HERE/'raw')/f'{arm}-{game_id}.json.gz'
    if path.exists() and not limit:
        return
    from .schedule import BOOK_HASH
    actual_hash=hashlib.sha256(Path(source).read_bytes()).hexdigest()
    if actual_hash!=BOOK_HASH:
        raise ValueError('ratings workbook does not match the frozen schedule')
    revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    engine_diff=subprocess.check_output(['git','diff','HEAD','--','native','core_src','b1'])
    switches=[]
    if arm.startswith('G'):
        source=intervene(source,game['teams']['AB'.index(game['stronger'])],arm)
    elif arm.startswith('C'):
        switches=[CANDIDATES[key] for key in arm.split('+')]
    elif arm=='FINAL2':
        switches=FINAL2
    elif arm=='ARCHERY':
        switches=list(ARCHER)
    elif arm in ('FINAL','REPEAT'):
        kept=json.loads((HERE/'kept.json').read_text())
        switches=[*ARCHER,*(CANDIDATES[key] for key in kept)]
    elif arm!='E1':
        raise ValueError(arm)
    row=play(game,source,arm,switches,limit)
    row['provenance']={'workbook_sha256':actual_hash,'head_at_start':revision,
                       'engine_diff_sha256':hashlib.sha256(engine_diff).hexdigest()}
    if not limit and (row['status']!='final' or row['invariants']!='passed' or row['restart_completion_ratio']!=1.):
        raise RuntimeError((arm,game_id,row['status'],row['invariants'],row['restart_completion_ratio']))
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(json.dumps(row,ensure_ascii=False).encode(),mtime=0))
    tmp.replace(path)
    print(arm,game_id,row['score'],row['trace_hash'],flush=True)


if __name__=='__main__':
    main()
