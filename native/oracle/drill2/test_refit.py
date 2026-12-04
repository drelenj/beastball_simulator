import ast
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from native.drill2_values import REFIT_SCHEMA, read_corrections
from native.oracle.drill2.fit import fit_stage
from native.oracle.drill2.refit import split_returns, strike_reference
from native.oracle.snapshot import restore
from native.oracle.test_rollout import prepared_scene
from native.prism_core import Option


def test_equal_moment_weight_with_varying_option_counts_and_errors():
    def row(count, value, error):
        return dict(options=[dict(cell='pass', h=1., r=value, se=error) for _ in range(count)])

    moments = [row(1, 1., 0.001), row(4, 3., 10.)]
    assert fit_stage(moments, equal_moments=True)['scale'] == pytest.approx(2.)
    assert fit_stage(moments, equal_moments=True)['fallback_se'] is None


def test_split_reference_cross_scores_best_strike_with_signed_return_and_cost():
    def option(index, cost, first, second):
        return dict(index=index, cost=cost, samples=[
            dict(net=value, continuation=0.) for value in [first]*12 + [second]*12])

    moment = dict(stage='archery', options=[
        option(0, 0, 0., 0.), option(1, 2, 6., -2.), option(2, 1, 0., 4.)])
    first, second = split_returns(moment)
    assert max(first, key=first.get) == 1 and max(second, key=second.get) == 2
    assert strike_reference([moment])['mean'] == -.5


def test_refit_runtime_uses_pinned_schema_beliefs_and_no_match_io(tmp_path):
    model = dict(schema=REFIT_SCHEMA, v_ref=.3, stages={
        s:dict(scale=.5, cells={'pass/under20/0':dict(correction=.25)})
        for s in ('carrier','archery')})
    file = tmp_path/'refit.json'
    file.write_text(json.dumps(model))
    pin = sha256(file.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match='schema'):
        read_corrections(file, pin)
    with pytest.raises(ValueError, match='sha256'):
        read_corrections(file, '0'*64, refit=True)
    points = read_corrections(file, pin, refit=True)
    hand = read_corrections(file, pin, refit=True, hand_units=True)
    file.unlink()
    driver, (view, belief, *_) = restore(prepared_scene()[0])
    view = replace(view,x=100-view.own_goal_x-15*view.attack_sign,y=50.)
    belief = replace(belief,tracks=())
    option = Option(SimpleNamespace(kind='pass'),2.,'playmaking','pass')
    driver.port.m.s.ball.x = -999.
    assert points.score('carrier',view,belief,[option]) == [1.25]
    assert hand.score('carrier',view,belief,[option]) == [2.5]
    tree = ast.parse(Path('native/drill2_values.py').read_text())
    for node in ast.walk(tree):
        if isinstance(node,ast.ImportFrom):
            assert not {'oracle','port','substrate','engine'}.intersection((node.module or '').split('.'))
