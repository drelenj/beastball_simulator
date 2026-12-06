"""Reproduce the RB-3.46b reference and record suppressed body contacts."""
import argparse
import json
from math import hypot
from pathlib import Path

from audit.native.soak.run import BOOK, CONFIGS, config, schedule
from native import ball_contact_clock as clock
from native.nbl_roster import load_nbl_workbook
from native.oracle.snapshot import Build


def replay(config_name, game, limit=None):
    rosters = load_nbl_workbook(BOOK, game['teams'], technical='explicit')
    driver = Build(game['seed'], config(rosters, CONFIGS[config_name]), rosters).create(record=False)
    driver.enable_stats()
    repeated = []
    original = clock.body_candidates

    def observe(match, candidates, ms):
        if candidates:
            state = match.s
            stamp = getattr(state.ball, '_native_contact_clock', None)
            for fraction, _, player_id, player, _, capsule_velocity in candidates:
                at = state.now + int(fraction*ms)
                if stamp is None or stamp[0] != at or player_id not in stamp[1]:
                    continue
                if repeated and (at, player_id)==(repeated[-1]['at_ms'],repeated[-1]['player']):
                    continue
                prior = next((row['data'] for row in reversed(match.e.log)
                              if row['t_ms']==at and row['event']=='keeper_contact'
                              and row['data']['player']==player_id),None)
                repeated.append(dict(
                    at_ms=at, step=driver.steps, remaining_ms=ms, player=player_id, prior=prior,
                    x=state.ball.x, y=state.ball.y, z=state.ball.z,
                    resumed_ball_velocity=(state.ball.vx,state.ball.vy,state.ball.vz),
                    motion_velocity=(player.vx,player.vy,player.vz), motion_speed=hypot(player.vx,player.vy),
                    capsule_velocity=capsule_velocity, capsule_speed=hypot(*capsule_velocity[:2]),
                ))
        return original(match,candidates,ms)

    clock.body_candidates = observe
    try:
        driver.play(limit)
    finally:
        clock.body_candidates = original
    result = driver.result()
    keep = ('status','invariants','score','trace_hash','state_hash','config_digest','steps')
    return dict(game=game, config=config_name, suppressed_body_contacts=repeated,
                **{key:result[key] for key in keep})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', choices=('FINAL2_K10','FINAL2_K10_CL','FINAL3_K10'))
    parser.add_argument('game_id')
    parser.add_argument('out',type=Path)
    parser.add_argument('--max-steps',type=int)
    args = parser.parse_args()
    game = next(row for row in schedule() if row['id']==args.game_id)
    result = replay(args.config,game,args.max_steps)
    args.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    if args.max_steps is None:
        assert result['status']=='final' and result['invariants']=='passed', result
