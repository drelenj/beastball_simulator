from dataclasses import replace
from math import sqrt

import pytest

from native.ladder import catch_capacity, catch_exponent, pass_target
from .test_prism_core import core_port
from .test_rb332 import scene
from .test_rb336 import port_with

ANCHOR = ('catch_curve_anchored',)
C6B = (*ANCHOR, 'catch_cutoff_4')


@pytest.mark.parametrize('miss', (0., .4, .9, 1.))
def test_capacity_keeps_the_70_anchor_and_existing_miss_limit(miss):
    assert catch_capacity(.7, miss, .4, ANCHOR) == pytest.approx(catch_capacity(.7, miss, .4))
    assert catch_capacity(.6, miss, .4, ANCHOR) >= catch_capacity(.6, miss, .4)
    assert catch_capacity(.8, miss, .4, ANCHOR) <= catch_capacity(.8, miss, .4)
    assert catch_capacity(.95, 1., .4, ANCHOR) == 0.


@pytest.mark.parametrize('flags', ((), ANCHOR, C6B))
def test_pass_cap_solves_the_engine_security_equation(core_port, flags):
    port = port_with(core_port, rb333=(*flags, 'pass_speed'))
    _, view, _ = scene(core_port)
    mass = port.m.assume['ball_mass_kg']
    view = replace(view, paired_fixes=flags, max_throw_speed=134.1,
                   ladder_data=(400, 7, (), 3., (('receiver', .6),), mass))
    capacity = port.m.native_catch_capacity(.6, .4)
    assert capacity == catch_capacity(.6, .4, mass, flags)
    safe = sqrt(2*capacity*(1/9)**(1/catch_exponent(flags))/mass)
    assert safe < 67.05
    speed = pass_target(view, 'receiver', 25.)
    assert speed == pytest.approx(safe)
    assert 1/(1+(.5*mass*speed**2/capacity)**catch_exponent(flags)) == pytest.approx(.90)
