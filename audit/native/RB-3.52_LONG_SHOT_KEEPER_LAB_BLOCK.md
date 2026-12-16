RB-3.52 — Long shots and the Keeper: diagnosis lab, vertical error design, outcome definitions

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any physical or cognitive ability applies to all athletes scaled by ability; no position-only or role-only constants; ratings are the only knobs; cognition reads beliefs only. Canon: Throw Accuracy controls accuracy to the intended target; throw velocity trades against precision; one catch model for everyone; Keepers normalised around 10 ft; goal is a semicircle of radius 3 m (front view); banded scoring under 10 m = 2, 10–20 m = 3, 20 m and beyond = 4.
Context: Python is the R&D environment for the form of the sport; the C++ engine (track CX) implements what is learned here. Nothing in this block changes a match default except Task 0.

LEAD REVIEW OF RB-3.51 (codex/rb-3-51 @ 9e17acc)
Verified: seed-1 PC7R 75–107 and PC9 409–470 replay identically (trace, state, digest).
Attribution: reach_by_ability alone carries PC8's change (without it: possessions 100 per team, boundary turnovers 42, interceptions 22 per game, 198 calls). It bundles the range cap removal with the removal of the negative-lane exclusion, the A4 veto and the 600 ms lockout, which were the hand-built risk model. The other four switches have no clear effect on these measures.
PC7R: the READ staging fix alone completed 18/18 planned exchanges with points per team unchanged (−2.4 ± 15.6).
PC9: the expected-points structure behaves as intended in the constructed tests (certain out −0.47 < hold +0.63; open 10 m +0.58 > contested 25 m −1.00), but the probabilities are far off (interception believed 0.65% vs 15.3%, out 0.49% vs 18.6%, target catch 53.2% vs 28.9%, shot goal 47.6% vs 31.0%) and two outcome definitions differ between forecast and observation (target-only catch; tackle within one decision interval against a forecast over the carry).
Main finding (lead, from the PC9 official records): long shots are an engine defect, not a decision defect. Seed 1: 408 shots released 60 m or more from goal; median speed 53.6 m/s; 84 went straight into the goal with no Keeper contact; 3 crossed a boundary; the rest were caught or touched, mostly by the Keeper at about 5–7 m in front of his line. Seed 2: 412 such shots, 101 goals, 3 boundary. Across PC9, 65–100 m shots convert 22–38%. At 4 points that is worth about 1 point per attempt, above a typical possession, so any sound decision system will shoot from midfield. The execution model explains part of it: port.py applies a uniform yaw error only (half-width √3·sd, sd = base·speed/67, base 1.5° at accuracy 0.70), so a 54 m/s shot from 70 m lands within about ±2.6 m laterally, inside the 3 m mouth, and there is no vertical (pitch) error at all. The Keeper's failure to touch a fifth of 60 m+ shots with well over a second of flight is unexplained. The 32 m shot cap and half-speed cap were hiding both.

BASE
codex/rb-3-52 from codex/rb-3-51 @ 9e17acc3ff6c63c2ad33439a8ee94bce829c7328. All existing references unchanged.

TASK 0 — New default with READ staging (owner ACCEPTED, 16 Dec 2026)
FINAL5 and FINAL5_K10 = FINAL4 and FINAL4_K10 + read_staging_stride. Every ATLAS and PC config that names FINAL4 gets a FINAL5 counterpart (FINAL5_K10_PC7R is the random-call one). Pin seed-1 references; FINAL4 references remain unchanged.

TASK 1 — Long-shot and Keeper diagnosis (no behaviour change)
a) From the PC9 and EB8 records (all seeds): every shot by 10 m distance band, speed band and elevation band: intended aim, realised lateral and vertical error at the goal plane, on-target rate, Keeper position at release (depth from goal line, lateral) and at the crossing, his ball belief age and intent (hold / position / save) at release and through the flight, when a save intent first formed, his reach margin and time available against time needed at the crossing, and the reason for no contact. Same for every goal from 30 m or more.
b) Controlled lab (shot lab, not a match): league-median 10 ft Keeper against shooters with Throw Power and Throw Accuracy 0.40 / 0.70 / 1.00; release 10–100 m in 10 m steps, central and wide; speeds half and full capacity; elevations flat, mid and lob; Keeper starts where his own positioning puts him for that ball location, and separately on his line; 200 shots per cell, seeded. Report on-target, save, goal per cell, and the Keeper reason codes.
c) Document the execution error model exactly as implemented (yaw, pitch, speed via Touch, fatigue), and every place a shot's vertical outcome is decided.

TASK 2 — Design proposals (lab prototypes only, no match config)
a) Vertical execution error from the same ratings: a pitch error on the same footing as yaw (Throw Accuracy, velocity–precision trade-off, fatigue on technique), so that lobs and line drives both carry vertical risk. Prototype behind a lab-only switch; rerun Task 1b.
b) Keeper long-ball defence: from Task 1, propose the smallest change that makes the Keeper's own perception, positioning and save choice handle a long ball the way his body allows (no Keeper-only physical boost; universal athlete properties only). Prototype in the lab only; rerun Task 1b.
c) For each prototype report the long-shot conversion by band, so the owner can set the ideal-game target.

TASK 3 — Outcome definitions for the expected-points currency (lead rulings, engineering)
a) Pass: one mutually exclusive outcome set, forecast and observed identically: target secures; another teammate secures; intercepted (opponent control); out of bounds; loose then won by own team; loose then won by opponent; dead or restart otherwise. A completion for team-value purposes is either teammate securing.
b) Carry: forecast and observe over the same horizon, the carry spell from the decision to the next release, stoppage, change of control or grounding. Report tackle, strip, out and free-run outcomes on that horizon.
c) Shot: on-target, saved and secured, saved loose, blocked, wide or high, goal; same horizon both sides.
d) Calibration gate for the next step (learned probabilities, RB-3.53): held-out pairings (two K10 pairings other than Garvian–Ala, 4 games each); per outcome |mean believed − observed| ≤ 3 percentage points, and every probability decile with at least 50 events within 10 points. Re-express the RB-3.51 PC9 reliability tables under these definitions without refitting.

GATES
a) Full suite; b) existing references unchanged; FINAL5 references pinned; c) Task 1 tables and lab reproducible from one command; d) Task 2 prototypes switch-isolated and absent from every match config; e) Task 3 re-expressed tables; f) determinism 1 vs 4 lanes; g) no hang.

DELIVERY
Push codex/rb-3-52 with checkpoint: gate table, the diagnosis tables, the implemented error model, the prototype lab results, the re-expressed reliability tables, open questions for the owner and designer with measured distributions, and seed-1 references for FINAL5, FINAL5_K10 and FINAL5_K10_PC7R. Facts first; proposals in their own section. Learned outcome probabilities, defensive answers and Over Match remain deferred.
