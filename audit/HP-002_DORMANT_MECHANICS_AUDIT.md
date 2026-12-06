# Dormant mechanics audit, first pass (Claude, 6 Dec 2026)

Method: one full league game (soak schedule game r000 seed 1, FINAL2_K10 on 72bd717, 92-75) under coverage.py over
native/ and core_src/; plus the configuration's switches. A function that never executes in a full game is either
(a) superseded by a newer version, (b) a tool or lab-only path, (c) a rare event that one game did not reach, or
(d) a mechanic that was built and is no longer reached. Only (d) is a problem. One game cannot separate (c) from (d)
for rare events; a multi-game pass is needed for those.

## (d) Built, meant to be live, not reached in today's game
| Mechanic | Built | Where | Why it is not reached |
|---|---|---|---|
| Carrier's response to contact: run through / brace / dodge (owner ruling 28 Oct) | native v0/3 | cognition_v3.carrier_contact | Called only from cognition_v3.decide, which PRISM CORE (RB-3.25) now uses only at restarts, hunts, the bench, dead balls and the snap hold. Live carriers decide through the CORE menus, which have no contact-response options. |
| Defender's contain vs drive choice (owner ruling 1 Nov: Judgment decides contain vs drive) | native v0/3 | cognition_v3.defender_contact | Same: bypassed in live play by PRISM CORE. |
| Off-ball hand-to-hand as decisions (push, stab, hip jockey; knock-downs by physics; owner rulings 1 Nov) | never built as decisions | - | Only the automatic body-contact shove in core_src/match.py contact kernel runs (about 57 contacts per lab drive). |
| Ball-ground exact bounce (RB-3.20a defect fix) | RB-3.20a | rulebook/ball_ground.contact (switch on) | contact() never executed in the game: needs a check whether loose and bounced balls go through this path at all. |
| PRISM agent selection / recognition / memory helpers | RB-3.2x | prism_registry.select_agent, recognize, remembered_position | Not called in the CORE path; check whether Focus-style memory is used anywhere else. |

## (c) Rare events not reached in one game (multi-game pass needed)
Officials' review (rulebook/review.py goal / boundary / contact calls; Authorities.review), injury (off by design),
fatigue-triggered substitution (backup to planned minutes; planned rotation ran), penalty shots, overtime.

## (a) Superseded, expected
core_src Engine.goal / tackle / foul / end_period / restart_release and others (replaced by rulebook installs);
core_src Match.arrow_decisions / c4c_keepers / pocket_plan_pass, Policy.targets (replaced by native cognition and
blitz_archery); cognition.archer_cycle_options (replaced by blitz_archery). Candidates to archive so they stop
misleading readers.

## (b) Tools and lab-only, expected
oracle/*, drill2/*, plays layer and play_options (lab), reports, audits, soak/run helpers, stats ledger (enabled
only with stats on).

## Switches off in FINAL2_K10 (12 of 53)
Tested and not kept: catch_curve_anchored, catch_cutoff_4, drill_v2*, blitz_turn_radius, blitz_boundary_segments,
blitz_release_course. Replaced: carry_seven (by carry_value), keeper_plant (by universal_set_speed). To check:
fast_cadence. Legacy flags that read 'off' but are superseded by rulebook versions: native config fatigue (fatigue is
live through rulebook fatigue_rotation / planned_rotation: energy 0.53-1.00 in a period), automatic_containment,
automatic_descent.
