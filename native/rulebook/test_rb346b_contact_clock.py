import json

import pytest

from native import ball_contact_clock as clock
from .test_rb34 import live
from .test_rb36 import rb3


def low_rebound(*, contact_layer=True):
    port = rb3(rb333=('contact_layer',) if contact_layer else ())
    state, engine, _, _ = live(port,'loose')
    state.restart = None
    ball = state.ball
    ball.x,ball.y,ball.z = 95.59,50.,.110
    ball.vx,ball.vy,ball.vz = -6.21,-.01,2.74
    keeper = next(p for p in state.players.values() if p.active and p.role=='keeper' and p.team=='B')
    keeper.x,keeper.y,keeper.z = 96.,50.,0.
    keeper.vx,keeper.vy = -14.95,-2.23
    keeper.next_action = state.now+500  # Hands unavailable. The capsule can still block.
    before = {keeper.id:(keeper.x,keeper.y,keeper.z)}
    keeper.x += keeper.vx*.002
    keeper.y += keeper.vy*.002
    pending = port.m.catch_contacts((ball.x,ball.y,ball.z),2,before)
    assert len(pending)==1 and pending[0].data['c4c_kind']=='body'
    assert pending[0].data['velocity'][2]<0 and pending[0].at==0
    return port.m,engine,state,keeper,before,pending


def test_low_keeper_block_advances_the_clock_with_one_contact():
    match,engine,state,keeper,before,pending = low_rebound()
    start = state.now
    match.process_events(pending,start,2,before)
    blocks = [row for row in engine.log if row['event']=='keeper_contact']
    assert len(blocks)==1 and blocks[0]['t_ms']==start
    assert state.now==start+2 and state.ball.vz>0
    assert clock.already_contacted(state.ball,keeper.id,start)
    assert not clock.already_contacted(state.ball,keeper.id,start+1)


def test_same_physical_loop_storms_when_the_contact_limit_is_disabled():
    match,engine,state,keeper,before,pending = low_rebound(contact_layer=False)
    start = state.now
    with pytest.raises(RuntimeError) as storm:
        match.process_events(pending,start,2,before)
    assert storm.value.args == ('event storm',)
    report = json.loads(storm.value.__notes__[0])
    assert report['timestamp_ms']==state.now==start
    assert len(report['last_events'])==20
    assert all(event['kind']=='touch' and event['actor']==keeper.id for event in report['last_events'])
    assert report['ball']['carrier'] is None
    assert len(report['nearest_players'])==5
    assert report['nearest_players'][0]['id']==keeper.id


def test_contact_witness_is_per_player_per_ball_and_ignores_course_version():
    port = rb3(rb333=('contact_layer',))
    state,engine,_,field = live(port,'loose')
    at = state.now
    ball = state.ball
    clock.mark_contacts(ball,at,(field.id,))
    ball.version += 1
    event = port.types.Event('acquire',field.id,data={'c1_contact':True})
    assert engine.c1_reason(event)=='same_millisecond_contact'
    another = next(p.id for p in state.players.values() if p.id!=field.id)
    assert not clock.already_contacted(ball,another,at)
    clock.mark_contacts(ball,at,(another,))
    assert clock.already_contacted(ball,another,at)
    assert clock.already_contacted(ball,field.id,at)
    assert not clock.already_contacted(port.types.Ball(),field.id,at)
