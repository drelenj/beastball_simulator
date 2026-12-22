# CX-H5 checkpoint (built by the lead)

Base `codex/cxh4` b42330692. Branch `claude/cxh5`. Built by Claude at the owner's request, so Codex should review it independently. IMPLEMENTED and TESTED, not ACCEPTED.

## What was wrong and what changed
| Fault | Change | File |
|---|---|---|
| Told to run at the carrier from rest, the defender stood still for up to 2.3 s: every first step out of line was braked away the next millisecond | A speed one step can create or remove is a standing start | specialists.cpp `follow` |
| Lead's rule: match the carrier's velocity while facing him, i.e. backpedal at a sprint | Square up: match him sideways, 2 m/s forward from 1.0 s before contact | `approach` |
| Mirrored each cut one reaction late, passed 0.7 to 1.1 m to the side | Read the cut from successive sightings 0.2 s ahead | `Motor::track` |
| No step into him at the right moment | One step across, aimed at the predicted miss, 0.075 to 0.2 s before closest approach | `step_across` |
| Hit priced at a full sprint with hand reach; wrap priced without body contact | Real approach speed; body contact needs trunk reach; a wrap includes it | defence.cpp |
| Tackling rating had no effect | Placement error, x5, moves the step | rule `chest_error` |
| A held runner pulled as if from rest at any speed | Leg drive falls linearly to zero at his own top speed | engagement.cpp |
| A ball a few cm outside one palm always bounced off | Falls back to the existing body trap, with the trap's lower odds | contest.cpp `cradled` |
| Lofts beyond the look-ahead were judged uncatchable, so the receiver ran on | Look ahead until the ball comes down | specialists.cpp `contest` |
| An uncalled pass was left alone even with nobody else near | It belongs to the best-placed man it flies towards | same |
| W6 dropped the time a called receiver has to move | Restored for unbroken flights | delivery.cpp |

Tried and removed because they did not help: a diving tackle from a chase, running with a one-arm hold, more grip strength, earlier braking, faster approach.

## Results
Fitting used TL1 seeds 1001 to 1336 and pass seeds 10001 to 10280. "Fresh" starts were run once, after the code was final.

| Gate | CX-H4 | CX-H5 | Verdict |
|---|---:|---:|---|
| CTest | 13/13 | 13/13 | PASS |
| TL1 tackles, standard 84 | 8 (10%) | 43 (51%) | FAIL (60%) |
| TL1 tackles, fresh 336 | - | 159 (47%) | FAIL (60%) |
| Two-handed holds, fresh | - | 60 of 167 (36%) | FAIL (60%) |
| Stalls; end-line or side exits in TL1 | 0; 2 | 0; 3 | not split by pressure |
| Tackling 0.4 / 0.7 / 1.0, fresh 336 each | 8/8/8 of 84 | 156 / 159 / 166 | rises, but within noise |
| Scripted straight, fresh 120 | - | 115 (96%) | PASS (90%) |
| Scripted curve, fresh 120 | - | 116 (97%) | PASS (90%) |
| Scripted late cut, fresh 120 | - | 98 (82%) | PASS overall (75%); 7 m/s from 4 m to the side 18 of 30 |
| Passes completed, 960 | 585 (61%) | fresh 729 (76%) | |
| Direct believed / completed | 48 / 71% | 68 / 80% | FAIL (5 points; 12 off) |
| Loft believed / completed | 51 / 28% | 53 / 48% | within 10 |
| Bounce believed / completed | 79 / 58% | 79 / 78% | within 10 |
| PL1 standard 72 | 26 | 35 | |
| Solo | 400/400 | 400/400 on time | PASS |
| Rung N | - | no verdict changed; loft catches 17,734 to 17,829 of 18,784 | PASS |
| CPU against CX-H4, median of 3 | 1 | base 1.01, ten visible 1.01 | H2 ratio about 1.30, at the limit |

Dodging runner, tackles of 200:
| Defenders | w | CX-H4 | CX-H5 |
|---:|---:|---:|---:|
| 1 | 0.5 | 35 | 134 |
| 1 | 1 | 21 | 100 |
| 1 | 2 | 9 | 67 |
| 2 | 0.5 | 64 | 175 |
| 2 | 1 | 39 | 112 |
| 2 | 2 | 9 | 38 |

At w = 2 a second defender makes it worse (38 against 67). They do not divide the work.

## Lead estimates, not measurements
`square_s` 1.0, `square_mps` 2.0 (professional tacklers 2.8 +- 1.1), `cut_read_s` 0.2, `cut_mix` 0.5, `chest_error` 5, `step_first` 0.3, `step_last` 0.8.

## Reproduce
As CX-H4. New: ladder rung `T2` (scripted runner), `CX_REPS` (TL1 repeats), `CX_FRESH` (seed offset). Fresh runs: TL1 `CX_REPS=48 CX_FRESH=7000`, T2 `CX_FRESH=500`, passes `CX_CALIBRATION=1 CX_H4=1 CX_FRESH=20000`.
