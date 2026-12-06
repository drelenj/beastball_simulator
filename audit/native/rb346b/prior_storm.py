"""Witness the historical infinite loop with only the watchdog enabled."""
import argparse
import json
from math import hypot
from pathlib import Path


def probe(game_id):
    from audit.native.soak.run import BOOK, CONFIGS, config, schedule
    from native import ball_contact_clock as clock
    from native.nbl_roster import load_nbl_workbook
    from native.oracle.snapshot import Build

    clock.already_contacted = lambda *_: False
    clock.mark_contacts = lambda *_: None
    game = next(item for item in schedule() if item['id']==game_id)
    rosters = load_nbl_workbook(BOOK,game['teams'],technical='explicit')
    driver = Build(game['seed'],config(rosters,CONFIGS['FINAL2_K10_CL']),rosters).create(record=False)
    driver.enable_stats()
    try:
        driver.play()
    except RuntimeError as error:
        if error.args != ('event storm',):
            raise
        note = json.loads(error.__notes__[0])
        last = note['last_events'][-1]
        assert last['data']['c4c_kind']=='body'
        player = driver.port.m.s.players[last['actor']]
        return dict(game=game,source='fae156f1615252215baaae5d811d4d19b0e0a69d',step=driver.steps,player=player.id,at_ms=note['timestamp_ms'],
                    motion_velocity=[player.vx,player.vy,player.vz],
                    motion_speed=hypot(player.vx,player.vy),
                    capsule_speed=hypot(*last['data']['c4c_hand_v'][:2]),watchdog=note)
    raise AssertionError(f'{game_id} reached the final without an event storm')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game_id')
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(probe(args.game_id),indent=2,sort_keys=True)+'\n')
