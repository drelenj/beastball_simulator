import gzip
import json
from pathlib import Path

from audit.native.keeper44.run import sweep_build
from audit.native.lab43.median import build, calculate
from audit.native.soak.run import CONFIGS, BOOK, preflight_reference
from native.nbl_roster import DEFAULT_BOOK, HISTORICAL_BOOK, load_canon_nbl, load_nbl_workbook
from native.oracle.matches import match_build
from native.roster import K10_KEEPER_BODY

TEAMS = ('Garvian Guardians','Ala Apex')


def test_k10_median_body_is_shared_across_generic_entry_points():
    expected = calculate()['roles']['keeper']['values']
    assert {key:expected[key] for key in K10_KEEPER_BODY}==K10_KEEPER_BODY
    for fixture in (build(1),match_build(1,roster='control'),sweep_build(3.048,1,0)):
        for roster in fixture.rosters.values():
            assert all({key:a.get(key) for key in K10_KEEPER_BODY}==K10_KEEPER_BODY
                       for a in roster.athletes if a.role=='keeper')
    old = build(1,book=HISTORICAL_BOOK)
    assert all(a.get('height_m')!=3.048 for a in old.rosters['A'].athletes if a.role=='keeper')
    prior = Path('audit/native/keeper44/pilot/h2.28-s01-o0.json.gz')
    saved = json.loads(gzip.decompress(prior.read_bytes()))
    assert sweep_build(2.28,1,0,book=HISTORICAL_BOOK).config.digest==saved['config_digest']


def test_k10_soak_uses_current_rosters_and_historical_preflight_is_available():
    assert BOOK==DEFAULT_BOOK and CONFIGS['FINAL2_K10']==CONFIGS['FINAL2']
    assert preflight_reference('FINAL2',HISTORICAL_BOOK)['score']=={'A':57,'B':117}
    normal = load_canon_nbl(TEAMS)
    explicit = load_nbl_workbook(DEFAULT_BOOK,TEAMS,technical='explicit')
    assert [normal[s].digest for s in 'AB']==[explicit[s].digest for s in 'AB']
