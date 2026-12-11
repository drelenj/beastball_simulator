"""Exercise standard handoff and screen motors in a controlled live state."""
from dataclasses import replace
from native import cognition as C
from native.rulebook.port import RulebookPort
from native.rulebook.test_rb317 import fixture



def main():
    parent, rosters = fixture()
    port = RulebookPort(1, replace(parent.config, rb333=('read_handoff','sustained_block')), rosters=rosters)
    s, e = port.m.s, port.m.e
    s.phase, s.now, s.restart, s.owner = port.types.Phase.LIVE, 60000, None, 'A'
    e.hunt_cleared = True
    giver, runner, defender = (s.players[pid] for pid in ('A:0','A:1','B:0'))
    giver.x, giver.y, giver.vx = 50., 50., 5.
    runner.x, runner.y, runner.vx = 49.5, 50., 18.
    s.ball = port.types.Ball(mode=port.types.BallMode.CONTROLLED,carrier=giver.id,
                             x=giver.x, y=giver.y,z=giver.hand_height,control_time=s.now,scoring=True)
    e.possession.pp = e.possession.tc = 'A'
    witness = dict(conflict_defender=defender.id, assignment='carrier')
    port.rb317.read_witness = witness
    admission = port.submit(C.ActionIntent('read','probe',giver.id,'handoff',runner.id,(51.2,50.),None,None,
                                          s.now,wait_ms=50,technique='read_handoff'))
    assert admission['status']=='accepted'
    port.rb317.read_witness = None
    s.now = admission['command'].release_ms
    assert s.now == 60050
    giver.x += .25
    runner.x += .9
    port.ball_motor()
    assert s.ball.carrier == runner.id
    assert port.rb317.read_gives[giver.id] == (runner.id,s.now)
    radius = (giver.radius+defender.radius)*port.m.assume['body_radius_scale']
    defender.x,defender.y = giver.x-radius+.02,giver.y
    defender.target = (runner.x,runner.y)
    screen = C.ActionIntent('screen','probe',giver.id,'block',defender.id,(runner.x,runner.y),None,None,
                            s.now,technique='read_handoff_screen')
    assert port.submit(screen)['status']=='accepted'
    port.rb317.update_blocks()
    assert (giver.id,defender.id) in port.rb317.engaged
    assert not [row for row in e.log if row['event']=='foul']
    for row in e.log:
        if row['event'] in ('handoff_start','handoff_complete','block_engaged'):
            print(row['event'],row['data'])


if __name__ == '__main__':
    main()
