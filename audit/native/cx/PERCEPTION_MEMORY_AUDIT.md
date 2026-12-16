# Perception and memory audit (lead)

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, config FINAL5_K10 (PRISM CORE on, `projected_beliefs` and `pass_speed` switches on).
Scope: what an athlete senses, how a sighting becomes a belief, how memory keeps and loses it, what is shared, and what hidden truth reaches a view. Gaze (BM-01) and distance-independent noise (RT-05) are covered elsewhere and only cross-referenced.
Main code: `native/port.py` `capture` (sensing), `view` and `core_tracks` (memory and the delivered view), `native/perception.py` `visibility` (occlusion), `native/prism_registry.py` (rating formulas), `native/turnovers.py` `projected` and `planning_belief` (projection used by cognition), `native/rulebook/port.py` (extra view data).

## How it works now (FINAL5)
1. Every 100 ms, `capture` builds one frame per athlete: a visibility mask (cylinder bodies, eye at 0.72 x height), a cone test on travel heading with an Awareness radar exception, Gaussian position noise from Clarity, and a velocity for each entity from the difference between this sighting and that observer's previous sighting of the same entity.
2. A view at time t uses the newest frame captured at or before t − 200 ms (`latency_ms`).
3. Memory (`core_tracks`): keep tracks younger than 2000 + 600 x (Focus − .70) ms, at most 20 + 8 x (Focus − .70) of them (ball first, then nearest). Remembered tracks keep their last-seen position; with `projected_beliefs` on, cognition projects them forward by velocity x age x (1 − .25 x (1 − Instinct)), and by look-ahead x (1 − .25 x (1 − Anticipation)) (`turnovers.projected`).

## Findings

### PM-01 Velocities are averaged across gaps between sightings (CONFIRMED; biased)
`port.py` `capture`: `vx,vy,vz = ((ox-old[1])/dt, …)` where `old` is the same observer's last sighting of that entity, however long ago. After a gap (out of the cone, occluded, beyond radar) the velocity is the average over the whole gap. For a ball under gravity this is the velocity at the middle of the gap, too far upward for a falling ball; after a cut or a deflection it points the old way. Evidence: RB-3.52 found a +4.46 m/s vertical bias in the Keeper's delivered ball velocity on untouched 60 m+ goals against +0.46 on touched shots. The Instinct velocity filter and Clarity's ball-flight recognition exist but are bypassed under PRISM CORE (`port.py:332, 338`, `not self.prism_core`), so nothing corrects it.
CX: REBUILD. Motion is perceived directly (with Clarity-scaled noise) or estimated only over consecutive frames, and a ball in flight is recognised as ballistic.

### PM-02 Eye height is 0.72 of stature (CONFIRMED; anatomy)
Viewer eye height `z + .72 x height` (`port.py:304`); the same 0.72 is the arrow origin (`port.py:595, 777`). Human eye height is about 0.93–0.94 of stature: for a 2.55 m athlete about 2.38 m, not 1.84 m. Lower eyes mean more occlusion by other bodies.
CX: eye and release heights from the body model (BM-10).

### PM-03 Players are seen only if their feet are visible (CONFIRMED; over-occlusion)
Occlusion endpoints are each player's ground position (`raw_entities` uses `q.z`, 0 when standing). A player counts as seen only if the line from the eye to his feet is clear of every other body cylinder (`perception.visibility`), so any body in between hides him even when his head and shoulders stand clear above. Anything within 2 m is always seen.
CX: visibility to body parts (head, torso), allowing partial sightings.

### PM-04 Memory does not degrade with age (CONFIRMED; canon gap)
Canon (Nov 23): Focus is how much and how long perceived information is retained and how close it stays to the original perception. Capacity and retention are implemented (19–22 tracks, 1.82–2.16 s on these rosters). The third part, drift with age (`remembered_position`, `FOCUS_DRIFT_MPS x (1 − Focus) x age`), is skipped in FINAL5 because `projected_beliefs` bypasses it (`core_tracks`). A remembered sighting stays exact apart from the forward projection.
Correction to RATINGS_AUDIT: its Focus row quoted the non-CORE formula (4 + 8 x Focus tracks, 1.4 + .6 x Focus s); the active formula is the one above.
CX: memory error grows with age, scaled by Focus.

### PM-05 Instinct and Anticipation are extrapolation fractions (record)
Instinct sets how far a remembered track is carried forward for its age (0.925 of the elapsed time at 0.70); Anticipation sets the same fraction for look-ahead. A low rating under-extrapolates. This is inference quality, consistent with the owner's confirmation that Instinct is inference (RT-06); "pulls perception toward the true state" is not modelled literally. CX: define both precisely in the spec.

### PM-06 Passers know teammates' exact Catching ratings and arm spans (CONFIRMED; canon violation)
With `pass_speed` on (FINAL5), every passer's view receives `ladder_data` with each active teammate's exact `catching` and `reach` (`native/rulebook/port.py:82–83, 272–277`); pass speed choice and the expected-points currency use them (`native/ep_currency.py:106, 167`; `native/ladder.py`). Canon (Nov 15): athletes may know which playbook slot a teammate holds, not his ratings. Canon (Nov 7): body dimensions are observable with error; capabilities are inferred. (Also flagged by the designer's audit, item #43.)
**Owner ruling (16 Dec 2026), knowledge of others' abilities:** athletes never know ratings. Each holds, for every teammate and opponent he has seen, a belief about what that player can do in physical terms (speed, acceleration, hands, arm, strength in contact), as a best estimate plus its uncertainty. Starting point: league-typical ability adjusted by the build he can see (height, mass, reach, perceived with error). Teammates start with a confident read from practice (narrow uncertainty, not exact); opponents start from league sense and visible build (season scouting deferred). During the game each observed event updates the belief (a catch made or dropped at a known speed, a sprint, a broken tackle); directly visible abilities such as speed are learned fastest. Instinct (inference) governs how quickly and accurately he updates. Decisions use both estimate and uncertainty. In-game memory only.
CX: replaces the exact teammate Catching and spans in `ladder_data`.

### PM-07 Everyone senses on the same clock with the same delay (ruled, FN-01)
All athletes sense every 100 ms at the same instants and receive frames exactly 200 ms late; Reaction changes only the decision interval. Owner ruling (16 Dec): reaction, latency and cadence scale with speed. CX: per-athlete sensing phase and latency on the scaled base.

### PM-08 Archers see everything (CHECK)
Platform viewers skip the cone and occlusion entirely (`perception.visibility`, viewer flag; `port.py:323`). From 5 m up most sight lines clear, but not all, and an Archer still faces one way. Field players see an Archer's full draw only inside their cone and within a fixed 70 m (`port.py` contact-layer branch). CX: Archers use the same perception with their platform height; the 70 m is replaced by the normal cone, distance noise and occlusion.

### PM-09 No sharing between teammates (owner decision, record)
Communication (M2) runs in null mode by owner decision (Nov 13): each athlete knows only what he sensed, plus public officiating signals and the pass signal (`pass_signal` switch). CX keeps the plumbing (CX-1 already carries it).

### PM-10 What a view legitimately contains (record, no defect)
Own body exactly (SELF-1); public officiating (phase, clocks, score, tackle count, possession status, frozen and immunity indicators, restart spot); the team's call; league-typical braking; observable wind-up cues (an opponent's pass or shot command in progress inside the cone, an Archer at full draw). These match canon.

## Requests to Codex for CX-1 C0
1. Confirm PM-01 by measuring, per entity type, the delivered velocity error against truth by gap since the previous sighting.
2. Confirm PM-03 with a constructed case: a tall player standing behind a shorter one, both in the cone.
3. List every other place a view or belief receives a teammate's or opponent's rating, exact body value or hidden intent (PM-06 class).
