import pytest

from audit.native.lab43.pilot343c import R2_CASES
from audit.native.lab43.run import drive_scene, run
from native.rulebook.plays import DEFENSE


def decisions(engine, job):
    return [row for row in engine.log if row['event']=='play_directive_decision'
            and row['data']['job']==job]


@pytest.mark.parametrize('defense', DEFENSE)
def test_block_is_offered_and_chosen_during_snap40_flight(defense):
    _,driver = drive_scene('S40','BLOCK',defense,'N',1)
    port = driver.port
    engine = port.m.e
    receiver = port.active_play.receiver
    while not any(row['event']=='control' for row in engine.log):
        assert driver.steps<100
        driver.advance()
    before_catch = [row['data'] for row in decisions(engine,'BLOCK') if row['data']['snap_flight']]
    assert before_catch
    assert all(row['protected']==receiver and row['player']!=receiver for row in before_catch)
    assert any(row['offered'] and row['chosen'] for row in before_catch)
    assert not any(row['event']=='play_directive_end' for row in engine.log)


def test_vert_keeps_its_snap40_start_at_the_end_of_hold():
    _,driver = drive_scene('S40','VERT','FREE','N',1)
    engine = driver.port.m.e
    while not decisions(engine,'VERT'):
        assert driver.steps<100
        driver.advance()
    hold_end = next(row for row in engine.log if row['event']=='snap_hold_released')
    assert decisions(engine,'VERT')[0]['t_ms']>=hold_end['t_ms']


@pytest.mark.parametrize('mirror', ('N','M'))
def test_jet_protects_receiver_from_snap_with_all_other_field_players(mirror):
    _,driver = drive_scene('R-opp10','JET','MAN',mirror,1)
    port = driver.port
    play = port.active_play
    engine = port.m.e
    expected = set(play.rails)-{play.receiver,play.jet}
    snapper = port.m.s.restart.rs['formation']['snapper']
    assert snapper in expected and len(expected)==9
    while play.jet_stage in ('set','staging'):
        assert driver.steps<100
        driver.advance()
    assert {pid for pid in play.rails if (job:=play.directive(pid)) and job[0]=='BLOCK'}==expected
    while not any(row['event']=='control' for row in engine.log):
        assert driver.steps<120
        driver.advance()
    chosen = {row['data']['player'] for row in decisions(engine,'BLOCK')
              if row['data']['protected']==play.receiver and row['data']['chosen']}
    assert chosen==expected
    assert any(intent.kind=='block' and intent.athlete in chosen for intent in port.intents)


@pytest.mark.parametrize('case', R2_CASES)
def test_block_waypoint_does_not_leak_into_neutral_zone_on_later_snap(case):
    assert run(*case)['snap_violations']==[]
