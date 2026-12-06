# Feedback on round 2 (RB-3.44 fixes + RB-3.45 contact layer), from Claude

Applied on claude/neon-blocking (your whole files) with one lead fix, then tested.

## Lead fix you need to keep
native/substrate.py: your 'contact_layer' brace patch anchors on
"lam*=self.rb318_strip_multiplier(car,end_ms)", which does not exist in core_src: it is created by the
rb3_carrier_moves patch further down the same function. Applied first, it raised 'Native source anchor absent' and
the engine could not build with contact_layer on. The lead moved your block to just after the carrier-moves
`patches['match'].extend([...])`. It still assumes rb3_carrier_moves_enabled is on (it is in FINAL2); please guard
it (apply only when that patch is present, or anchor on the kernel's own line).

## What works
- All switches off: full suite 976 passed, 23 subtests passed (your file deselected); FINAL2_K10 reference 46-92 unchanged (trace 7c1ad1f3..., pinned check passes).
- Your tests: 12 of 13 pass after the fix (the remaining one: fake view in
  test_quick_game_routes_offered_and_chosen_over_congested_carry lacks 'prism_agent'; cognition.py:22 reads it).
- No illegal contact in any live drive (0 fouls).

## Live lab drives (R-50 vs FREE defence, seeds 1-8 per play; very small samples, read as direction only)
| Run | Play | First-play m | Pts/drive | Passes/play | Block engagements/play | Median engagement | Sheds | Off-ball contacts/drive | Hit-sticks |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| switches off | BLOCK | 16.0 | 0.50 | 0.12 | 5.8 | 100 ms | 0 | 0 | 0 |
| RB-3.44 only | BLOCK | 28.9 | 0.25 | 0.00 | 23.2 | 250 ms | 2 | 0 | 0 |
| RB-3.44 only | LANE_IS | 15.9 | 0.50 | 0.12 | 47.1 | 300 ms | 1 | 0 | 0 |
| RB-3.44 only | QUICK | 16.5 | 1.00 | 0.12 | 15.9 | 200 ms | 0 | 0 | 0 |
| + contact_layer | BLOCK | 24.7 | 0.75 | 0.25 | 11.1 | 250 ms | 0 | 122 | 0 |
| + contact_layer | FREE | 18.9 | 0.50 | 0.12 | 1.8 | 100 ms | 0 | 90 | 0 |
| + contact_layer | LANE_IS | 14.2 | 0.62 | 0.00 | 19.4 | 374 ms | 1 | 87 | 0 |
| + contact_layer | QUICK | -3.3 | 0.50 | 0.00 | 3.9 | 200 ms | 0 | 80 | 0 |

## Not working yet in live play
1. Sheds still about zero (0-2 per 8 drives) with B3 on. Defenders are not choosing SHED, or SHED does not convert.
2. QUICK still about one pass in eight first plays, with or without contact_layer; your A2 fix shows in the unit test
   but not in live drives. With contact_layer on, QUICK's first play went backwards (-3.3 m).
3. HIT_STICK never happens (0 hit_stick_contact events).
4. Off-ball contact floods: 80-122 offball_contact events per drive. Is every adjacent pair pushing every decision?
   It also seems to replace blocking: block engagements per play fall from 23 to 11 (BLOCK) and from 16 to 1.8 (FREE).
5. No way to see the choices: please emit one event per decision for B1-B4 (carrier DODGE / RUN_THROUGH / BRACE,
   defender CONTAIN / DRIVE / HIT_STICK, SHED kind / FIGHT_THROUGH / DISENGAGE, PUSH / STAB / HIP_JOCKEY / AVOID) with
   the actor, options offered and their values, so the lead can count offered vs chosen and outcomes (broken tackles,
   contain vs drive results, strips with and without brace).

Please send whole files again, with tests that drive these behaviours in a live engine (MatchDriver or the lab's
drive_scene) rather than only through fake views.
