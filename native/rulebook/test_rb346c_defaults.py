import json
import sys

from audit.native.soak import run as soak
from audit.native.soak.summary import BOUNDARY_KEEP_METRIC, boundary_counts
from native import run as game
from native.rulebook import run as rb_game


def test_soak_preflight_without_config_selects_final5_k10(monkeypatch):
    row = dict(status='final',invariants='passed',score={'A':70,'B':105},trace_hash='trace',config_digest='cfg')
    seen = []

    def reference(name, book):
        seen.append((name,book))
        return row

    def play(name, teams, seed, *, book):
        seen.append((name,book))
        assert seed==1 and teams==soak.DEFAULT_TEAMS
        return row

    monkeypatch.setattr(soak,'preflight_reference',reference)
    monkeypatch.setattr(soak,'play',play)
    assert soak.main(['preflight'])==0
    assert seen==[('FINAL5_K10',soak.BOOK)]*2


def test_game_and_json_export_default_to_final5_k10(monkeypatch,tmp_path):
    expected,_ = soak.match_inputs('FINAL5_K10')
    for runner in (game,rb_game):
        path = tmp_path/(runner.__name__+'.json')
        monkeypatch.setattr(sys,'argv',[runner.__name__,'--max-steps','2','--out',str(path)])
        runner.main()
        data = json.loads(path.read_text())
        assert data['config_digest']==expected.digest
    assert soak.CONFIGS['FINAL3_K10']==soak.CONFIGS['FINAL2_K10_CL']


def test_keep_counts_only_pass_preceding_boundary():
    possessions = [
        dict(end_reason='boundary',terminal='pass'),
        dict(end_reason='out_of_bounds',terminal='attempt'),
        dict(end_reason='boundary',terminal='control'),
        dict(end_reason='boundary',terminal=None),
        dict(end_reason='interception',terminal='pass'),
    ]
    assert BOUNDARY_KEEP_METRIC=='boundary_after_pass'
    assert boundary_counts(possessions)==dict(boundary_after_pass=1,boundary_after_attempt=1,
                                             boundary_after_control=1,boundary_unclassified=1)


def test_median_lab_cli_builds_the_default_contact_arm_without_running_a_drive(monkeypatch,tmp_path):
    from audit.native.lab43 import run as lab

    seen = []

    def run(*row, book, switches):
        seen.append(switches)
        return {'drive':{'end_reason':'stub'}}

    monkeypatch.setattr(lab,'run',run)
    monkeypatch.setattr(lab,'schedule',lambda *_: [('R-50','FREE','FREE','N',1)])
    monkeypatch.setattr(sys,'argv',['lab43',str(tmp_path)])
    try:
        lab.main()
    except SystemExit as exit:
        assert not exit.code
    else:
        raise AssertionError('CLI did not return an exit status')
    assert seen==[(*soak.CONTACT_SWITCHES, 'read_handoff', 'read_staging_stride')]
