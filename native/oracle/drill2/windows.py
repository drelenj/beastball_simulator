"""Original-match windows, possession starts and compact fidelity witnesses."""
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
from time import process_time

from native import cognition
from native.oracle.harness import EventHorizon
from native.oracle.snapshot import capture
from native.port import digest

from .actions import actions
from .mine import make_build, write_json
from .possessions import start_key


def state_hash(port):
    s, e = port.m.s, port.m.e
    return digest(dict(config_digest=port.behavior_digest,public_rules=asdict(e.possession.public()),
                       restart_results=dict(e.restart_results),now=s.now,period=s.period,phase=s.phase.value,
                       game_ms=s.game_ms,play_ms=s.possession_ms,score=dict(s.score),ball=asdict(s.ball),
                       players={p.id:asdict(p) for p in s.players.values()}))


def continuation(port, events, reason):
    if port.m.s.phase == port.types.Phase.FINAL or reason in ('end_period','match_final','time_limit'):
        return None
    award = next((e for e in reversed(events) if e['event']=='restart_awarded'),None)
    team = award['data']['team'] if award else port.m.e.possession.pp
    return start_key(port,team,events) if team else None


def capture_game(data, directory):
    start = process_time()
    build,_ = make_build(data['seed'])
    driver = build.create()
    port = driver.port
    by_step = defaultdict(dict)
    for row in data['moments']:
        by_step[row['step']][row['decision']] = row
    active = []
    s, engine = port.m.s, port.m.e
    snaps = directory/'moments'
    snaps.mkdir(exist_ok=True)

    def select(view,belief,tail,interrupts,release_times):
        row = by_step[driver.steps].get(view.observation_id+'/decision')
        if row:
            options, cut = actions(view,belief,row['stage'])
            row['options'] = [e.data for e in options]
            row['cut'] = cut
            prepared = view,belief,tail,interrupts,release_times
            snap = capture(build,driver,prepared=prepared,compact=True)
            snap.save(snaps/(row['rank']+'.gz'))
            active.append((row, EventHorizon(port,row['team'],'possession'), len(engine.log),
                           len(port.trace.data), snap.prefix_hash,s.now))
        return cognition.decide(view,belief)

    while not driver.final:
        before = len(engine.log)
        if driver.steps in by_step:
            driver.advance(select,capture_context=True)
        else:
            driver.advance()
        events = engine.log[before:]
        for witness in active[:]:
            row, horizon, first, offset, prefix, now = witness
            reason = horizon.consume(engine.log[max(before,first):],None) or horizon.after_step(None,(),())
            if not reason and s.now-now<120000 and not driver.final:
                continue
            chunk = engine.log[first:]
            trace = sha256(b'oracle-branch/1/'+bytes.fromhex(prefix))
            trace.update(port.trace.data[offset:])
            trace.update(digest(chunk).encode())
            row['original'] = dict(reason=reason or 'time_limit',events_hash=digest(chunk),
                                   trace_hash=trace.hexdigest(),state_hash=state_hash(port))
            active.remove(witness)
    result = driver.result()
    assert all(result[k]==data[k] for k in ('trace_hash','state_hash','score'))
    assert all('original' in m for m in data['moments'])
    write_json(directory/f"mine-{data['seed']}.json", dict(data,
               capture_cpu_s=process_time()-start))
