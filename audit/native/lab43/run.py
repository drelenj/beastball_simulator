"""Run the start-of-drive lab over a stable scenario/arm/mirror/seed schedule."""
import argparse
import gzip
import json
from pathlib import Path
from time import process_time
import traceback

from native.oracle.scenes import SCHEMA, scene
from native.oracle.harness import EventHorizon
from native.rulebook.plays import OFFENSE, DEFENSE
from .median import build

SCENARIOS = {'S40':40.,'R-own40':40.,'R-50':50.,'R-opp40':60.,
             'R-opp30':70.,'R-opp20':80.,'R-opp10':90.}
MIRRORS = ('N','M')
MAX_LIVE_MS = 40000


def schedule(pilot=False):
    for scenario in (('R-50','R-opp10') if pilot else SCENARIOS):
        for offense in (('FREE','BLOCK','JET') if scenario=='R-opp10' else OFFENSE):
            for defense in DEFENSE if SCENARIOS[scenario]<80 else DEFENSE[:2]:
                for mirror in MIRRORS:
                    for seed in range(1,3 if pilot else 51):
                        yield scenario,offense,defense,mirror,seed


def drive_scene(scenario, offense, defense, mirror, seed, *, record=False, book=None, switches=()):
    spot = SCENARIOS[scenario]
    spec = dict(schema=SCHEMA,phase='dead',archer_horizon_ms=MAX_LIVE_MS,
                state=dict(now=60000,period=1,live_ms=60000,game_ms=540000,
                           possession_ms=30000,tackle_count=0,score={'A':0,'B':0},
                           owner='A',ends={'A':0.,'B':100.}),
                restart=dict(team='A',x=spot,y=50.,kind='snap40' if scenario=='S40' else 'scrim',
                             reason='period_start' if scenario=='S40' else 'lab43'))
    match_build = build(seed,book=book,switches=switches) if switches else build(seed,book=book)
    return scene(spec,build=match_build,mirror=mirror,record=record,
                 tactics={'A':(offense,'FREE'),'B':('FREE',defense)})


def terminal_event(events):
    return next((row for row in events if row['event'] in ('goal','foul_award','boundary','restart_awarded',
                                                          'tackle_count','period_end')),None)


def end_reason(events, observed, reason, prior_pass=False):
    names = {row['event'] for row in events}
    if 'goal' in names or 'foul_award' in names:
        return 'score'
    if 'boundary' in names:
        return 'out_of_bounds'
    award = next((row['data']['reason'] for row in events if row['event']=='restart_awarded'),None)
    if award in ('first_tackle','retained_tackle','second_tackle','nth_tackle') or 'tackle_count' in names:
        return 'tackle'
    if award == 'possession_expiry':
        return 'play_clock'
    if observed and observed['event']=='control' and prior_pass:
        return 'interception'
    if 'handoff_fumble' in names or any(row['event']=='release' and row['data'].get('kind')=='loose'
                                      and row['data'].get('forced') for row in events):
        return 'fumble'
    return 'other_turnover' if reason=='turnover' else reason


def interceptions(rows):
    passing_team = None
    count = 0
    for row in rows:
        kind,data = row['event'],row['data']
        if kind == 'release':
            player = data.get('player')
            passing_team = player.split(':',1)[0] if player and data.get('kind')=='pass' else None
        elif kind == 'control':
            count += passing_team is not None and data['player'].split(':',1)[0] != passing_team
            passing_team = None
        elif kind in ('restart_awarded','restart_release','boundary','goal'):
            passing_team = None
    return count


def summary(rows, origin, start_live, event_live, event_x, reason):
    score = [row['data'] for row in rows if row['event'] in ('goal','foul_award')]
    return dict(metres=event_x-origin,end_reason=reason,live_ms=event_live-start_live,
                points=sum(row['points'] for row in score if row['team']=='A'),
                score=score, tackles=sum(row['event']=='tackle_count' for row in rows),
                passes=sum(row['event']=='release' and row['data'].get('kind')=='pass' for row in rows),
                interceptions=interceptions(rows),
                arrows=sum(row['event']=='arrow_release' for row in rows),
                freezes=sum(row['event']=='freeze' for row in rows))


def archer_summary(rows, authority):
    totals = {team: dict(arrows=0, freezes=0, carrier_freezes=0, off_ball_freezes=0,
                         freeze_fumbles=0, freeze_turnovers=0,
                         freeze_points_left=authority.remaining(team)[1]) for team in ('A','B')}
    arrows = {}
    loose_from = None
    for row in rows:
        kind, data = row['event'],row['data']
        if kind == 'arrow_release':
            team = data['player'].split(':',1)[0]
            arrows[data['arrow']] = team
            totals[team]['arrows'] += 1
        elif kind == 'freeze' and data.get('arrow') in arrows:
            team = arrows[data['arrow']]
            totals[team]['freezes'] += 1
            carrier = data['was_carrier']
            totals[team]['carrier_freezes' if carrier else 'off_ball_freezes'] += 1
            if carrier:
                totals[team]['freeze_fumbles'] += 1
                loose_from = team
        elif loose_from and kind in ('control','restart_awarded','goal','foul_award'):
            owner = data['player'].split(':',1)[0] if kind == 'control' else data.get('team')
            totals[loose_from]['freeze_turnovers'] += owner == loose_from
            loose_from = None
    return totals


def run(scenario,offense,defense,mirror,seed,*,book=None,switches=(),observer=None):
    cpu = process_time()
    _,driver = drive_scene(scenario,offense,defense,mirror,seed,book=book,switches=switches)
    port = driver.port
    s,e = port.m.s,port.m.e
    if observer is not None:
        observer.attach(e)
    horizon = EventHorizon(port,'A','possession')
    origin = s.restart.x
    initial = s.live_ms
    first = None
    first_restart = s.restart.native_id
    start = None
    reason = None
    recover_reason = None
    was_pass = False
    fumbled = False
    terminal_x = origin
    terminal_live = initial
    rows = []
    while not driver.final and s.live_ms-initial < MAX_LIVE_MS:
        before = len(e.log)
        ball = s.ball
        driver.advance()
        events = e.log[before:]
        if start is None:
            snap = next((row for row in events if row['event']=='restart_release'),None)
            if snap:
                start = snap['live_ms']
        rows.extend(events)
        turnover = horizon.consume(events,None) or horizon.after_step(None,(),())
        if any(row['event']=='foul_award' and row['data'].get('points',0)>0 for row in events):
            turnover = 'score'
        tick_fumble = any(row['event']=='handoff_fumble' or
                          row['event']=='release' and row['data'].get('kind')=='loose'
                          and row['data'].get('forced') for row in events)
        # A restart replacement changes the ball object. The causal event
        # preserves the live spot even when the succeeding award relocates it.
        stop = terminal_event(events)
        if turnover and stop is None:
            stop = next((row for row in events if row['event']=='control'
                         and s.players[row['data']['player']].team!='A'),None)
        if stop:
            terminal_x = stop['data'].get('crossing',stop['ball'])[0]
            if stop['event']=='restart_awarded' and s.ball is not ball:
                terminal_x = ball.x
            terminal_live = stop['live_ms']
        else:
            terminal_x,terminal_live = s.ball.x,s.live_ms
        reason = end_reason(events,stop,turnover,was_pass or ball.mode.value=='passed' or interceptions(events)>0)
        if reason == 'other_turnover':
            reason = recover_reason or ('fumble' if fumbled or tick_fumble else reason)
        if first is None and start is not None and (stop or turnover or s.phase.value!='live'):
            first = summary(rows,origin,start,terminal_live,terminal_x,
                            reason or 'other_dead_ball')
        for row in events:
            if row['event']=='release':
                was_pass = row['data'].get('kind')=='pass'
                fumbled = tick_fumble
            elif row['event'] in ('control','restart_release'):
                if row['event']=='control' and s.players[row['data']['player']].team!='A':
                    recover_reason = 'interception' if was_pass else 'fumble' if fumbled else None
                else:
                    recover_reason = None
                was_pass = False
                fumbled = False
            elif row['event']=='handoff_fumble':
                fumbled = True
        if turnover:
            break
    else:
        reason = 'cap' if not driver.final else 'match_final'
    if start is None:
        raise ValueError(f'no snap before {reason}')
    drive = summary(rows,origin,start,terminal_live,terminal_x,reason)
    if first is None:
        first = dict(drive)
    first['directives'] = [r for r in rows if r['event'].startswith('play_directive_')
                           and r['data']['restart_id']==first_restart]
    drive['directives'] = [r for r in rows if r['event'].startswith('play_directive_')]
    violations = [r for r in rows if r['event']=='snap_violation']
    jet = [dict(r,data=dict(r['data'])) for r in rows if r['event'] in ('jet_snap','jet_snap_secure','jet_exchange','jet_carry')]
    for r in jet:
        if r['event']=='jet_snap':
            formation = next(x for x in e.log if x['event']=='scrimmage_formation'
                             and x['data']['restart_id']==r['data']['restart_id'])
            r['data']['motion_ms'] = r['t_ms']-formation['t_ms']
    result = driver.result()
    observed = {} if observer is None else observer.summary(rows)
    if 'read_handoff' in switches:
        from audit.native.rh48.evidence import collect

        observed['read_handoff'] = collect(rows)
        observed['run_by_runs'] = result['run_by_runs']
    return dict(**observed,scenario=scenario,offense=offense,defense=defense,mirror=mirror,seed=seed,
                trace_hash=result['trace_hash'],state_hash=result['state_hash'],
                config_digest=result['config_digest'],first_play=first,drive=drive,
                snap_violations=violations,jet=jet,archer=archer_summary(rows,e.rb),cpu_s=process_time()-cpu,steps=driver.steps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--shards',type=int,default=1)
    parser.add_argument('--shard',type=int,default=0)
    parser.add_argument('--book',type=Path)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--config',choices=('FINAL5_K10','FINAL4_K10','FINAL3_K10','FINAL2_K10','FINAL3_K10_RH'),default='FINAL5_K10')
    from audit.native.soak.run import CONTACT_SWITCHES
    args = parser.parse_args()
    if not 0<=args.shard<args.shards:
        parser.error('invalid shard index')
    args.out.mkdir(parents=True,exist_ok=True)
    switches = () if args.config=='FINAL2_K10' else CONTACT_SWITCHES
    if args.config=='FINAL5_K10':
        switches = (*switches, 'read_handoff', 'read_staging_stride')
    elif args.config in ('FINAL4_K10','FINAL3_K10_RH'):
        switches = (*switches, 'read_handoff')
    expected_digest = build(1,book=args.book,switches=switches).config.digest
    failures = 0
    for row in list(schedule(args.pilot))[args.shard::args.shards]:
        key = '-'.join(map(str,row))
        path = args.out/(key+'.json.gz')
        if path.exists():
            previous = json.loads(gzip.decompress(path.read_bytes()))
            if previous['config_digest'] != expected_digest:
                parser.error(f'{path} belongs to a different configuration')
            continue
        try:
            result = run(*row,book=args.book,switches=switches)
            tmp = path.with_suffix('.tmp')
            tmp.write_bytes(gzip.compress(json.dumps(result,sort_keys=True).encode(),mtime=0))
            tmp.replace(path)
        except Exception:
            (args.out/(key+'.failed')).write_text(traceback.format_exc())
            failures += 1
            print(key,'failed',flush=True)
            continue
        (args.out/(key+'.failed')).unlink(missing_ok=True)
        print(key,result['drive']['end_reason'],flush=True)
    raise SystemExit(bool(failures))


if __name__=='__main__':
    main()
