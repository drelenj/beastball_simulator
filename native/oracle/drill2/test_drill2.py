from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from native.blitz_archery import choose_groups
from native.drill2_values import Corrections, SCHEMA, cell, read_corrections
from native.oracle.drill2.actions import crn_seed
from native.oracle.drill2.fit import fit_stage, relative
from native.oracle.drill2.grade import continuation_table
from native.oracle.harness import branch_seed
from native.prism_core import Menu, Option
from native.oracle.test_rollout import prepared_scene
from native.oracle.snapshot import restore


def test_branch_seed_pairs_actions_without_changing_v1():
    assert crn_seed('a',5)==int.from_bytes(sha256(b'oracle/2/a/5').digest()[:8],'big')
    assert crn_seed('a',5)!=crn_seed('a',6)
    assert branch_seed('a',0,5)!=branch_seed('a',1,5)


def test_heldout_possessions_excluded_and_attack_sign_symmetric():
    from native.oracle.drill2.windows import start_key
    games=[dict(seed=2001,possessions=[dict(key='A/1/restart',net=2)]),
           dict(seed=2033,possessions=[dict(key='A/1/restart',net=99)])]
    assert continuation_table(games)=={key:dict(mean=2,n=1) for key in ('A/1/restart','restart')}
    s=NS(attack_sign=lambda team: (-1 if team=='B' else 1),ball=NS(x=70.))
    p=NS(m=NS(s=s))
    assert start_key(p,'B',[])=='B/1/turnover'
    assert start_key(p,'A',[dict(event='restart_awarded',data=dict(spot=[30.,50.],team='A'))])=='A/1/restart'


def test_relative_return_uses_paired_draws_and_next_owner_score():
    def option(hand,net):
        return dict(kind='pass',cell='pass',hand=hand,samples=[dict(net=x,continuation=-.5) for x in net])
    m=relative(dict(stage='carrier',options=[option(1,[2,6,3]),option(3,[0,4,1])]))
    a,b=m['options']
    assert (a['r'],b['r'],a['h'],b['h'])==(1,-1,-1,1)
    assert a['se']==b['se']==0.
    model=fit_stage([m],10)
    assert model['scale']==pytest.approx(-1)
    assert model['cells']['pass']['correction']==pytest.approx(0.)


def test_child_abstention_and_price_after_correction():
    v=NS(registry_ratings=[('archery',1.),('disruption',1.)],core_entropy='fixed')
    # The common no-nomination value must stay zero after the fit.
    def valuate(stage,options):
        return [3*o.value if o.intent is not None else 0. for o in options]
    strike=Option('strike',1.,'disruption','strike')
    wait=Option('hold',0.,'archery','hold')
    for price,kind in [(.9,'strike'),(1.6,'hold')]:
        menu=Menu(v,valuation=valuate,stages=('disruption',))
        got=choose_groups(menu,[strike],[wait],price_after=price)
        assert got.intent==kind


def test_v2_loader_is_pinned_and_runtime_is_belief_only(tmp_path):
    payload=dict(schema=SCHEMA,v_ref=1.,stages={s:dict(scale=2.,cells={}) for s in ('carrier','archery')})
    path=tmp_path/'values.json'
    path.write_text(json.dumps(payload))
    pin=sha256(path.read_bytes()).hexdigest()
    model=read_corrections(path,pin)
    with pytest.raises(ValueError,match='sha256'):
        read_corrections(path,'0'*64)
    path.unlink()
    driver,(v,b,_)=restore(prepared_scene()[0])
    goal=100.-v.own_goal_x
    v=replace(v,x=goal-v.attack_sign*15,y=50.)
    option=Option(NS(kind='pass'),2.,'playmaking','pass')
    before=model.score('carrier',v,b,[option])
    driver.port.m.s.ball.x=0.
    next(iter(driver.port.m.s.players.values())).a.catching=0.
    assert before==model.score('carrier',v,b,[option])==[4.]
    assert model.score('carrier',replace(v,x=50.),b,[option])==[2.]
    # Explicit firewall: the live feature module has no world, port, or offline imports.
    import ast
    tree=ast.parse(Path('native/drill2_values.py').read_text())
    for node in ast.walk(tree):
        if isinstance(node,ast.ImportFrom):
            assert not {'oracle','port','substrate','engine'}.intersection((node.module or '').split('.'))


def test_archery_cell_uses_delivered_target_and_course():
    v=NS(x=0.,y=50.)
    b=NS(tracks=[NS(entity='opponent',x=40.,y=50.)],ball_course=NS(x=25.,y=50.))
    o=Option(NS(target='opponent'),1.,'suppression','strike')
    assert cell(v,b,'suppression',o)=='offball/30to60/10to25'
    assert cell(v,b,'disruption',o)=='carrier/30to60'


def test_force_exact_emitted_action_preserves_following_decisions():
    from native import cognition
    from native.oracle.harness import ForceEmitted, run
    snapshot=prepared_scene()[1]
    driver,prepared=restore(snapshot,record=False)
    v,b,_=prepared
    actual,record=cognition.decide(v,b)
    forced=run(driver,prepared=prepared,force=ForceEmitted(v.athlete,actual.decision_id,actual,record),
               stop='time',max_ms=700)
    other,prepared=restore(snapshot,record=False)
    normal=run(other,prepared=prepared,stop='time',max_ms=700)
    assert forced['forced_intent']==actual.kind
    assert forced['trace_hash']==normal['trace_hash']
    assert forced['events']==normal['events']


def test_exactly_two_opt_in_soak_arms_and_independent_vref():
    from audit.native.soak.run import CONFIGS
    assert CONFIGS['FINAL2_D2']==(*CONFIGS['FINAL2'],'drill_v2')
    assert CONFIGS['FINAL2_D2V']==(*CONFIGS['FINAL2_D2'],'drill_v2_vref')
    assert all('drill_v2' not in CONFIGS[k] for k in ('FINAL2','FINAL2_C6A','FINAL2_C6B'))


def test_continuation_changes_sign_for_next_owner_and_terminal_is_zero():
    from native.oracle.drill2.windows import continuation
    s=NS(phase='live',attack_sign=lambda t:-1 if t=='B' else 1,ball=NS(x=90.))
    p=NS(m=NS(s=s,e=NS(possession=NS(pp='B'))),types=NS(Phase=NS(FINAL='final')))
    assert continuation(p,[],'turnover')=='B/0/turnover'
    assert continuation(p,[],'end_period') is None
    s.phase='final'
    assert continuation(p,[],'score') is None


def test_match_preloads_v2_and_pins_behavior_fingerprint(tmp_path):
    snapshot=prepared_scene()[0]
    cfg=snapshot.build.config
    payload=dict(schema=SCHEMA,v_ref=1.2,stages={s:dict(scale=1.1,cells={}) for s in ('carrier','archery')})
    path=tmp_path/'v2.json'
    path.write_text(json.dumps(payload))
    pin=sha256(path.read_bytes()).hexdigest()
    enabled=replace(cfg,rb333=(*cfg.rb333,'drill_v2'),drill_values_path=str(path),
                    drill_values_sha256=pin)
    assert enabled.record()['drill_values_sha256']==pin and enabled.digest!=cfg.digest
    build=replace(snapshot.build,config=enabled)
    driver=build.create(record=False)
    path.write_text('{}')
    with pytest.raises(ValueError,match='sha256'):
        build.create(record=False)
    path.unlink()
    driver.play(15)
    assert driver.steps==15


def test_pressure_and_distance_cell_shrinkage_toward_zero():
    rows=[dict(seed=1,options=[dict(cell='carry',h=0.,r=3.,se=1.) for _ in range(5)])]
    # Five unit-precision observations and k=5 median-weight units halve the residual.
    assert fit_stage(rows,5)['cells']['carry']['correction']==pytest.approx(1.5)
    assert fit_stage(rows,10)['cells']['carry']['correction']==pytest.approx(1.)
