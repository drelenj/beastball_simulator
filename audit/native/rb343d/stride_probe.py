"""Exercise the actual JET toss release with a controlled post-snap sighting."""
from dataclasses import replace
import json

from audit.native.lab43.run import drive_scene
from native.cognition import ActionIntent, Track
from native.play_options import jet_exchange_option


def probe(speed_scale):
    _, driver = drive_scene('R-opp10','JET','MAN','N',1)
    port = driver.port
    engine, state = port.m.e, port.m.s
    while not any(row['event'] == 'jet_snap_secure' for row in engine.log):
        driver.advance()

    play = port.active_play
    runner, receiver = (state.players[pid] for pid in (play.jet,play.receiver))
    # Author a clean sighting outside handoff reach. Hold the receiver's next
    # decision until the nominated command runs, while the runner moves normally.
    runner.x, runner.y = receiver.x+1., receiver.y+4.
    runner.vx, runner.vy = 0., -4.
    port.reflex_pending.pop(receiver.id, None)
    driver.next_dec[receiver.id] = state.now+600
    view, _ = port.view(receiver.id, state.now)
    view = replace(view,play_directive=('JET_EXCHANGE',runner.id,()))
    sighting = Track(runner.id,runner.team,runner.role,runner.x,runner.y,runner.vx,runner.vy,state.now)
    base = ActionIntent('probe','probe',receiver.id,'hold',None,None,None,None,state.now)
    option = jet_exchange_option(view,(sighting,),base)
    assert option.intent.technique == 'jet_toss'
    intent = replace(option.intent,speed=option.intent.speed*speed_scale)
    assert port.submit(intent)['status'] == 'accepted'
    for _ in range(15):
        driver.advance()
    exchanges = [row['data'] for row in engine.log if row['event']=='jet_exchange'
                 and row['data']['restart_id']==play.restart_id]
    return dict(speed_scale=speed_scale,nominal_speed_mps=intent.speed,exchanges=exchanges)


if __name__ == '__main__':
    good, slow = probe(1.), probe(.55)
    completed = next(event for event in good['exchanges'] if event['outcome']=='completed')
    assert completed['kind']=='toss' and 0<completed['flight_ms']<=350
    assert slow['exchanges'][-1].get('reason')=='rejected_jet_stride'
    print(json.dumps([good,slow],indent=2,sort_keys=True))
