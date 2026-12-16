# Ball, throwing and catching audit (lead)

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, config FINAL5_K10, patched kernel (`patched_core_FINAL5/`).
Scope: the ball's flight, the throw (choice of technique, speed and trajectory; execution and error), and catching, interception and deflection. Earlier registers are cross-referenced, not repeated: BM-02, BM-03, BM-04, BM-07, BM-15, FN-03, FN-04, PM-01, PM-06.
Main code: `native/rulebook/ball_material.py` (flight and `launch_for`), `native/prism_core.py` pass techniques (`:185–221`), `native/ladder.py` `pass_target`, `native/throw_speed.py`, `native/cognition_rb3.py` `shot_speed`, `native/port.py` release (`:567–760`), patched `catch_contacts` and `native/reaction_clock.py` `hands_delay`.

## Findings

### BT-01 One trajectory family: no real lob or arc (CONFIRMED; vertical game)
`launch_for` solves only the flatter root at a given speed, elevation between −1.2 rad and 45° (`ball_material.py:85–118`). Pass "techniques" (`prism_core.py:196–199`) differ by aim height: `fast` 1.6 m, `loft` 2.4 m, `bounce` at two-thirds of the distance at ball height, plus `wait`. A "loft" is the same flat throw aimed 0.8 m higher, not a lob. With the `pass_speed` switch on (FINAL5) all techniques use the same nominal speed, so `fast` is no faster. High-arc lobs over a defender and arcing shots exist only in the RB-3.52 lab. Line drives as a deliberate choice ("humming") do not exist either: speed is set by the receiver, not chosen for a flat, fast ball.
CX: NEW. Trajectory is a real choice: speed and elevation (both roots), release height (BM-15), bounce point.

### BT-02 Pass speed is set for the receiver's exact hands, under a fixed cap (CONFIRMED)
`ladder.pass_target`: speed = min(the receiver's safe catch speed from his exact Catching (PM-06), 80, 0.5 x max throw speed, max(35, 62.6, distance / 0.25)); `throw_speed.release_speed` without `pass_speed`: distance / 0.4 s, capped at min(80, 0.5 x max), labelled "PRIMITIVE constants, unsearched". The half-arm cap exists because a 58 m/s pass of 6 m was dropped in isolation (catch model, FN-03).
CX: REBUILD. Speed chosen by the passer from his belief about the receiver (PM-06 replacement) and the risk of interception, within his own arm; catch physics scaled per the FN-03 ruling.

### BT-03 Shots never use the full arm (CONFIRMED)
`cognition_rb3.shot_speed` caps shots at min(80, 0.5 x max throw speed); full speed only under the RB-3.50d `throw_speed_search` switch (off in FINAL5). The velocity–precision trade-off (canon, Nov 3) is therefore never chosen by the shooter.
CX: REBUILD with BT-01: shot speed and trajectory chosen, error rising with speed.

### BT-04 Execution error (CONFIRMED; record and gaps)
Yaw: uniform, half-width √3 x σ, σ = base(Throw Accuracy) x speed / 67 (`port.py` release). Pitch: only from Touch, ±2(1 − Touch) degrees (RB-3.52; RB-3.53 adds a pitch error on the yaw footing). Speed: ±8% x (1 − Touch) / 0.3 with `pass_speed`. Missing error sources: throwing on the run, off balance, while held or hit, across the body (BM-02), from a jump. Fatigue's effect on technique (canon Oct 28: less than on physical ratings, scaled by the technique rating) should be confirmed on Throw Accuracy (request 2).
CX: REBUILD. Error from the body's state at release, scaled by Throw Accuracy and Touch.

### BT-05 Catch readiness ignores whether the catcher has seen the ball (CONFIRMED)
Hands set by P(set by t) = 1 − exp(−(t − t_obs)/τ), τ = 0.12 s x (1.3 − .6 x awareness) x Reflex gain, where t_obs is when the ball last changed course for everyone (release, deflection, bounce), not when this player first saw it (patched `catch_contacts`; `reaction_clock.hands_delay` adds only an unset delay if he was moving fast). The intended receiver starts up to 500 ms earlier on a pass signal. So a defender or receiver with his back to the ball sets his hands on the same clock as one watching it (with BM-01 and BM-04: blind catches and blind interceptions).
CX: REBUILD. Readiness starts from the athlete's own perception of the ball (gaze, occlusion), plus the pass signal for the receiver.

### BT-06 Reach is a fixed sphere at chest height (CONFIRMED)
Catchable while the ball passes within 0.9 x arm reach of a hand point fixed at 0.62 x stature (`types.hand_height`), or a scoop below 0.4 m within body radius + 0.65 m. No reaching overhead beyond the sphere, no jump (BM-07), no dive for field players (BM-08), no hand side (BM-04).
CX: REBUILD with the body model (hands as limbs, reach envelope relative to torso, jump and dive).

### BT-07 Interceptions and deflections use the same model (record)
Opponents catch with the same reach, readiness and security as receivers; an unsecured contact deflects, keeping a fixed 0.2 of the ball's speed (`deflection_speed_kept`), or is a parry for a Keeper. Swatting or tipping on purpose is not a separate choice. Canon (Oct 29) asks for one airborne-contest system covering catches, swats, jump balls and blocks (BM-07).

### BT-08 Bounced shots and teammate redirection (CHECK; canon)
In the shot flight phase the ball's first ground contact ends the free flight (`ball_material` patch: `stop_at_ground`, event `ground`); whether a bounced shot can still score needs confirming (request 3). Canon (Nov 3) wants a bounce option usable for skip passes and angle shots into goal. The shooter's teammates cannot touch a shot in flight (`catch_contacts`: `s.phase==Phase.FLIGHT and p.team==s.tail_owner`), so no tip-ins or redirections by the attack; canon covers deflections by defenders (credited to the shooter) and own goals. **Owner ruling (16 Dec 2026):** a teammate may tip or redirect a shot; the goal is valued from the last offensive player to touch the ball, exactly as if he had passed or shot from that point (a touch within 3 m is a carry goal, 7); defensive touches never change the value (rulebook 5). The engine differs twice: the attack cannot touch its own shot in flight, and `rulebook/scoring.py` keeps the band of the original release through all later touches. CX: REBUILD (teammates may play a shot in flight; scoring reads the last offensive touch).

### BT-09 Bounce pass fixed at two-thirds (record)
The bounce point is always two-thirds of the way to the receiver (`prism_core.py:210`), using the ball material's bounce (horizontal kept 0.44, restitution 0.6). CX: the bounce point is a chosen parameter (BT-01).

### BT-10 Dribble must be removed (owner ruling)
**Owner ruling (16 Dec 2026): players cannot dribble; the dribble is ruled out of the sport** (supersedes the one-dribble rule of Nov 3 and Nov 14 in the lead's records; this also settles the designer audit's canon question #54). The engine still carries it: the `dribble` intent and target (`native/cognition.py:102, 845–847`, chosen when a carrier sees no teammate, aimed 5 m ahead), release handling and aim height (`native/port.py:427, 567, 594, 711, 757`), the one-dribble rule and second-dribble foul (`native/rules.py:28, 100, 156, 172–199, 371`; `native/rulebook/period_start.py:69`), and the self-recatch exception `dribble_replay` in the patched kernel (`catch_contacts`, `advance_ball`). CX: no dribble anywhere; a carrier may not recover his own release except as the rules otherwise allow.

### BT-11 Ball flight model (record; ruled)
Quadratic drag k 0.0005 /m, bounce horizontal kept 0.44, restitution 0.6, roll deceleration 3 m/s², 2 m/s roll threshold, 5 ms substeps (`ball_material.py`): a fictional material set by the lead under an owner ruling (21 Nov). Every forecast uses the same model, so athletes' predictions are exact given what they perceive; their error comes from perception (PM-01). No spin, as canon. Ball mass and size: owner ruling (16 Dec) to be set by a throw lab (FN-04).

## Requests to Codex for CX-1 C0
1. For BT-01, list every place a trajectory, aim height or technique is chosen, with its fixed numbers.
2. For BT-04, confirm whether fatigue reduces Throw Accuracy and Touch at release, and by how much.
3. For BT-08, state exactly what the engine does when a shot touches the ground before the goal plane, with a constructed test.
