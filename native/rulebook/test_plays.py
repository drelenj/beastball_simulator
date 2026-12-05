from math import hypot
from types import SimpleNamespace as NS

import pytest

from audit.native.lab43.run import SCENARIOS, drive_scene
from native.cognition import ActionIntent
from native.oracle.snapshot import capture, restore
from native.play_options import directive_option
from native.prism_core import Menu, Option
from native.rulebook.plays import STRONG, WEAK, assignment


@pytest.mark.parametrize('scenario', SCENARIOS)
@pytest.mark.parametrize('mirror', ('N','M'))
def test_legal_bunch_and_one_to_one_alignment(scenario,mirror):
    _,driver = drive_scene(scenario,'VERT','MAN',mirror,1)
    port = driver.port
    s = port.m.s
    f = s.restart.rs['formation']
    line = SCENARIOS[scenario]
    edge = line + (20.5 if scenario=='S40' else 5.5)
    assert s.restart.y==50
    assert f['spots'][f['snapper']]==(line,50.)
    assert f['spots'][f['receiver']]==(line-(10. if scenario=='S40' else 5.),50.)
    others = [p for p in s.players.values() if p.active and p.team=='A' and p.role=='field'
              and p.id not in (f['snapper'],f['receiver'])]
    assert len(others)==9
    assert all(p.x==line-1 and abs(p.y-50.)>=f['lane_half_width'] for p in others)
    lanes = STRONG+WEAK if mirror=='N' else tuple(100.-y for y in STRONG+WEAK)
    assert sorted(p.y for p in others)==sorted(lanes)
    marks = port.active_play.marks
    assert len(marks)==len(set(marks.values()))==11
    for defender,attacker in marks.items():
        p,q = s.players[defender],s.players[attacker]
        expected_x = edge + (1.5 if attacker==f['receiver'] else 0.)
        assert p.x==expected_x
        assert hypot(100.-p.x,p.y-50.)>20.
        if hypot(100.-expected_x,q.y-50.)>20.:
            assert p.y==q.y


@pytest.mark.parametrize('scenario', tuple(SCENARIOS)[:5])
def test_zone_anchors_outside_own_zone(scenario):
    _,driver = drive_scene(scenario,'FREE','ZONE','M',1)
    anchors = driver.port.active_play.anchors
    assert len(anchors)==len(set(anchors.values()))==11
    assert all(hypot(x-100.,y-50.)>=21.-1e-9 for x,y in anchors.values())
    assert assignment(((0,0),(2,0)),((1,0),(0,0)))==(1,0)


def test_vert_uses_menu_and_retains_original_y_until_trigger():
    _,driver = drive_scene('R-50','VERT','MAN','N',1)
    port = driver.port
    first = port.active_play
    for _ in range(100):
        driver.advance()
        decisions = [r for r in port.m.e.log if r['event']=='play_directive_decision'
                     and r['data']['job']=='VERT' and r['data']['chosen']]
        if decisions:
            break
    assert decisions
    for event in decisions:
        pid = event['data']['player']
        intent = next(i for i in reversed(port.intents) if i.athlete==pid)
        assert intent.aim[1] == first.rails[pid]
    first.end(port.m.e,'release',first.rails)
    assert all(first.directive(pid) is None for pid in first.rails)


def test_block_belief_option_selects_nearest_admissible_threat():
    intent=ActionIntent('i','d','A:actor','support',None,(0.,0.),None,None,0)
    def track(entity,team,x,vx=0.):
        return NS(entity=entity,team=team,role='field',x=x,y=50.,vx=vx,vy=0.)
    tracks = (track('A:holder','A',50.),track('B:frozen','B',51.,-8.),
              track('B:far','B',55.,-8.),track('B:near','B',53.,-8.))
    view = NS(play_directive=('BLOCK',None,(50.,)), team='A',athlete=intent.athlete,
              x=40.,y=50.,attack_sign=1,own_goal_x=0.,zone_radius=20.,
              body_reach=tuple((t.entity,1.23) for t in tracks),
              status_indicators=(('B:frozen','red'),),
              registry_ratings=(('playmaking',.7),),core_entropy='test')
    option,_ = directive_option(view,None,tracks,intent,{'believed_carrier':('A:holder','A')})
    selected = Menu(view).choose('support',[Option(intent,1.,'playmaking','support'),option])
    assert selected.intent.kind=='block' and selected.intent.target=='B:near'
    assert selected.intent.aim==(50.,50.)


def test_tactic_slots_and_assignment_survive_snapshot_without_config_change():
    build,driver = drive_scene('R-50','VERT','MAN','M',1,record=True)
    for _ in range(23):
        driver.advance()
    restored,_ = restore(capture(build,driver))
    assert restored.port.config==build.config
    assert restored.port.tactics==driver.port.tactics
    assert restored.port.active_play==driver.port.active_play
    for _ in range(10):
        driver.advance()
        restored.advance()
    assert restored.result()['trace_hash']==driver.result()['trace_hash']
    assert restored.result()['state_hash']==driver.result()['state_hash']


def test_goal_line_center_displacement_mirrors():
    _, one = drive_scene('R-opp10','VERT','MAN','N',1)
    _, two = drive_scene('R-opp10','VERT','MAN','M',1)
    def center(driver):
        port = driver.port
        state = port.m.s
        snapper = state.restart.rs['formation']['snapper']
        pid = next(p for p,mark in port.active_play.marks.items() if mark==snapper)
        return state.players[pid].y
    assert center(one)+center(two)==pytest.approx(100.)
