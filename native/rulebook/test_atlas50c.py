"""Regression scenes for textual departures. No numeric cue tuning."""
from hashlib import sha256
import json
from unittest.mock import patch

import pytest
from audit.native.soak.run import CONFIGS,schedule
from native.attack_reads import revised
from . import test_atlas50b as old
from .adaptive import EB6_PRIOR,EB6_SHA,load
from .atlas import bucket
from .playbook import legal_calls


def test_prior():
    data=EB6_PRIOR.read_bytes()
    assert sha256(data).hexdigest()==EB6_SHA
    t=json.loads(data)
    assert t['source_run']=='49444219309' and t['snaps']==39514
    assert t['games']==sorted(g['id'] for g in schedule())
    cells,_,weights=load(v6=True)
    assert weights==pytest.approx(dict(offence=2429.183238609542, defence=429.0330285609768))
    assert t['eb']['offence']['tau2']==0
    for kind,dist in [('snap40',60),*[('scrim',x) for x in (70,60,40,20,10)]]:
        a,b=legal_calls(kind,dist,CONFIGS['FINAL4_K10_ATLAS_EB6'])
        assert (a,b)==legal_calls(kind,dist,CONFIGS['FINAL4_K10_PC6'])
        for count in range(3):
            assert all((bucket(kind,dist,count),x[:2],y) in cells for x in a for y in b)


def read(name,marks,seen=None,role='R',kept=False,age=500):
    return revised(name,role,dict({'R':(-5,0,0,0)},**(seen or {})),marks,age,300,kept,True)


def test_mesh_absent_A_does_not_mean_sitting():
    assert not read('Mesh',{3:(2,1,0,0)})


@pytest.mark.parametrize('card,mark',[('Orbit',8),('Sweep',9),('Glance',9),('Return',8)])
def test_read_closing_runner_sideways(card,mark):
    opponents={4:(1,5,0,0),8:(2,7,0,0),mark:(1,7,0,-1)}
    assert read(card,opponents,{'B':(2,5)})[0][1]=='give'
    opponents[mark]=(1,7,-1,4)
    assert read(card,opponents,{'B':(2,5)})[0][1]!='give'


def test_stick_motion_and_outlet():
    assert read('Stick',{5:(3,14,0,-1)},{'B':(5,12)})[0][1]=='C'
    assert read('Stick',{5:(3,14,0,1)},{'B':(5,12),'C':(2,27)})[0][1]==5
    for n,target in [('Stick','S'),('Seam','G')]:
        s=old.script(n)
        s.recycle=True
        s.decision(dict(choice='play:CARD:5',branch='counter',frozen=[]))
        assert read(n,{},kept=s.kept)==[('exit',target)]


def test_dagger_clear_must_be_seen_running():
    m={5:(4,3,1,0),6:(4,25,0,0)}
    assert not read('Dagger',m,{'D':(11,20)})
    assert read('Dagger',m,{'D':(11,20),'C':(6,20,1,0)})[0][1]=='D'


def test_return_jump_after_keep():
    seen={'J':(5,-20,-2,0)}
    m={11:(5,-15,0,-2)}
    assert read('Return',m,seen)[0][1]==5
    assert read('Return',m,seen,kept=True)==[('counter','H')]


@pytest.mark.parametrize('name',['Switch','Scissors'])
def test_both_follow_C_requires_two_positive_observations(name):
    seen={'C':(3,20),'D':(5,10)}
    m={6:(3,21,1,0)}
    assert ('first','D') not in read(name,m,seen)
    assert read(name,{**m,5:(3,21,1,0)},seen)[0][1]=='D'
    trade=read(name,{**m,5:(5,10,1,0)},seen)
    assert trade[0][1]==(5 if name=='Switch' else 'F')


def test_scissors_late_only_excludes_diagonal():
    seen={'C':(3,20),'D':(5,10)}
    assert read('Scissors',{5:(3,21,1,0),6:(3,21,1,0)},seen,age=1700)[0][1]=='D'
    assert read('Scissors',{},seen,age=1700)==[('exit',20)]


def test_leak_jump_and_follow():
    assert read('Leak',{11:(4,0,0,-1)},{'J':(1,-15)})[0]==('first','H')
    assert read('Leak',{10:(4,0,1,0),11:(4,0,1,0)},{'H':(1,-15)})==[('exit',15)]


def test_wheel_has_no_handler_width_gate():
    assert read('Wheel',{8:(4,-6,1,0)},{'G':(4,-5),'F':(1,-16)})[0][1]=='F'


def test_sweep_checks_keep_before_return():
    assert read('Sweep',{3:(2,0,-1,0)},kept=True)==[('first',5),('counter','E')]


def test_seam_reads_vertical_marks():
    for i in (5,7,10,11,8):
        opts=read('Seam',{6:(3,1,0,0),i:(4,1,1,0)},{'D':(4,2)})
        assert (opts[0][1]=='D')==(i!=8)


def test_missing_leverage_is_not_outside():
    assert ('first','B') not in read('Mirror',{10:(1,4,0,1)})
    assert ('first','J') not in read('Glance',{},kept=True)


def test_screen_first_step_and_turn():
    assert not read('Screen',{8:(2,0,1,0)},{'E':(0,4,0,0)})
    assert read('Screen',{8:(2,0,1,0)},{'E':(0,4,1,0)})[0][1]=='F'
    assert read('Screen',{7:(4,9,0,-1)},{'F':(4,5)},role='F')==[('exit','S')]


def test_power_channel_motion_and_trailing_return():
    assert read('Power',{4:(2,8,0,-1)})[0][1]==18
    assert not read('Power',{4:(2,8,0,1)},{'B':(2,10),'R':(0,3),'G':(0,2)})
    assert read('Channel',{5:(2,8,0,-1),6:(2,25,0,1)})[0][1]==19


def test_boot_convergence_and_drive():
    assert read('Boot',{3:(4,8,0,-1),9:(4,-8,0,1),2:(4,3,0,1)},{'A':(3,1)})[0][1]==14
    assert read('Boot',{4:(4,5,0,1)},{'B':(4,10)},kept=True)[0][1]=='C'


def test_relay_jump_on_D():
    assert read('Relay',{6:(0,20,0,-1)},{'D':(0,10)},role='B')[0][1]=='E'


def test_no_extra_pressure_interval(monkeypatch):
    original=old.scene
    def active(*args,**kwargs):
        v,b=original(*args,**kwargs)
        return old.replace(v,paired_fixes=(*v.paired_fixes,'playbook22_attacks_v2')),b
    monkeypatch.setattr(old,'scene',active)
    with patch('native.attack_options.rb.release_time_s',return_value=.2):
        for t,expected in [(.19,True),(.2,False),(.25,False)]:
            with patch('native.attack_options.rb.time_to_contact',return_value=t):
                assert old.handler('Divide')['attack_read']['pressure']==expected


@pytest.mark.parametrize('name',old.CARDS)
def test_card(monkeypatch,name):
    monkeypatch.setattr(old,'PC6',(*old.PC6,'playbook22_attacks_v2'))
    for mirror,kind in [('N','scrim'),('M','snap40')]:
        old.test_live(monkeypatch,name,mirror,kind)
