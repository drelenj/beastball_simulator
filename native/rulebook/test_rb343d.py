import pytest

from audit.native.lab43.median import build
from audit.native.lab43.run import archer_summary, drive_scene
from native.oracle.scenes import SCHEMA, scene


def test_authored_restart_issues_match_opening_archer_budgets():
    ref = build(1).create()
    ref.port.m.e.native_sync()
    _, lab = drive_scene('R-50','FREE','FREE','N',1)
    for team in ('A','B'):
        assert lab.port.m.e.rb.remaining(team) == ref.port.m.e.rb.remaining(team) == (5,5)


def test_scene_can_override_archer_budget():
    spec = dict(schema=SCHEMA,phase='dead',state=dict(owner='A',period=1),
                restart=dict(team='A',x=50.,y=50.,kind='scrim'),
                archer_remaining={'B':{'arrows':2,'freezes':1}})
    _, driver = scene(spec,build=build(1))
    assert driver.port.m.e.rb.remaining('A') == (5,5)
    assert driver.port.m.e.rb.remaining('B') == (2,1)
    spec['archer_remaining']['B']['freezes'] = 6
    with pytest.raises(ValueError,match='invalid Archer budget override'):
        scene(spec,build=build(1))


def test_archer_summary_distinguishes_fumble_from_turnover():
    _, lab = drive_scene('R-50','FREE','FREE','N',1)
    def event(kind, **data):
        return dict(event=kind,data=data)
    rows = [event('arrow_release',player='B:archer',arrow='arrow-1'),
            event('freeze',player='A:f1',arrow='arrow-1',was_carrier=True),
            event('control',player='A:f2'),
            event('arrow_release',player='B:archer',arrow='arrow-2'),
            event('freeze',player='A:f2',arrow='arrow-2',was_carrier=True),
            event('restart_awarded',team='B'),
            event('arrow_release',player='B:archer',arrow='arrow-3'),
            event('freeze',player='A:f3',arrow='arrow-3',was_carrier=False)]
    assert archer_summary(rows,lab.port.m.e.rb)['B'] == dict(
        arrows=3,freezes=3,carrier_freezes=2,off_ball_freezes=1,
        freeze_fumbles=2,freeze_turnovers=1,freeze_points_left=5)


def test_jet_menu_distinguishes_handoff_toss_and_no_exchange():
    from types import SimpleNamespace as NS
    from native.cognition import ActionIntent, Track
    from native.play_options import jet_exchange_option

    base = ActionIntent('i','d','A:receiver','hold',None,None,None,None,0)
    view = NS(body=NS(vx=0.,vy=0.,z=0.,height=2.4,reach=1.25),team='A',x=85.,y=50.,
              delivered_ms=100,own_skills=(),registry_ratings=(),body_reach=(('A:jet',1.25),),
              body_height=(('A:jet',2.4),),play_directive=('JET_EXCHANGE','A:jet',()),
              rb3_handoff_block_enabled=True,max_throw_speed=70.,rb335=('projected_beliefs',))
    near = Track('A:jet','A','field',86.,50.,0.,4.,100)
    far = Track('A:jet','A','field',86.,53.,0.,4.,100)
    stopped = Track('A:jet','A','field',86.,53.,0.,0.,100)
    assert jet_exchange_option(view,[near],base).intent.kind == 'handoff'
    toss = jet_exchange_option(view,[far],base).intent
    assert toss.kind == 'pass' and toss.technique == 'jet_toss'
    assert toss.height == pytest.approx(1.44)
    assert jet_exchange_option(view,[stopped],base) is None
