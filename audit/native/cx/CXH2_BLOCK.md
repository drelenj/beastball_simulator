CX-H2: REAL LIMBS, FAST FLIGHT, AND CERTIFIED SKILLS IN LIVE PLAY (from the lead, Claude, 21 Dec 2026)
Base: codex/cxh 2e6cbe24. New branch: codex/cxh2. This absorbs CX-6S, which is cancelled as a separate block.

LEAD REVIEW OF CX-H: numbers reproduced, 13/13 CTests, recommended for acceptance. Causes of both open problems are found:
- Catching: every body segment has the same 84 mm radius, so forearms are 17 cm thick. The hand window was also too small for the real ball (lead spec error).
- Slowdown: four fast paths test flight.magnus, which is now the lift limit and never zero, so they are always off.
A working prototype is on origin/claude/cxh-lead-prototype (01f61f04e = speed, f904241c4 = limbs). Use it as reference, not as finished code. If you cannot reach it, this block is enough.

One commit per step, tests green at each. Do not tune a value to pass a gate. Report failures as failures.

S1. Real limb thickness
In build_body, for every segment: radius = sqrt(segment mass / (1050 x pi x segment length)), segment mass = body mass x its mass fraction. Put 1050 in physical-v2.txt as body_density. At 1.87 m and 100 kg: head and neck 99 mm, trunk 156, arm 49, hand 31, leg 67, foot 40.
Remove limb_radius. Its other users (navigation, specialists, plans, defence, delivery) must take the radius of the segment they mean: trunk for avoidance and body width, head and neck for the neck band, arm or hand for reach.
Re-aim the standing ankle wrap script at the real ankle; it drops to 13/39 otherwise.

S2. Hand windows
two_window = swat_window = ball radius + 0.068 m; one_window = ball radius + 0.010 m. Store the two clearances and compute the windows, so a different ball changes them. With this ball: 0.162, 0.162, 0.104.
Refit k_fix, the catch, tackle, fall, escape and strip tables after S1 and S2.
Gate: secured >= 90% of catchable in-air passes at each of 5, 10, 15 and 20 m. Prototype before refit: 98.3, 95.4, 93.3, 91.9%.

S3. Speed
- The fast paths depend on the spin of the ball in question, never on the lift limit. In delivery.cpp: packed lanes, shared first derivative, early range check, bounce range bound. In flight_table.cpp: the residual-hop shortcut.
- Packed lanes: lanes.hpp:126 uses material.drag without the drag coefficient. Use the speed-dependent resistance and include lift from the leg's start.
- Spinning flights: fourth-order steps of 40 ms with a root solve for the ground, instead of 1 ms steps. The true ball in the world keeps the 1 ms step.
- Add a second speed fixture: as cx_minute, but the carrier's ten teammates start 4 to 14 m ahead of him in his view and defenders 20 m ahead. The present one never lets him see a receiver.
Gates: flight error against the 1 ms law <= 1 cm over 1.8 s, one bounce included. Choices >= 99% identical to the slow version on both fixtures. First fixture <= 1.2 x CX-6R. Second fixture target <= 2 x CX-6R (prototype 4.6 x); if you miss it, deliver the profile. Report start-up time too: building the flight table takes seconds.

S4. Aiming under drag
The first guess for each arc must include drag. Correct until the miss is inside the hand window or 8 corrections are spent, and stop early when it converges. Check against Flight::aim as oracle on 2,000 random targets at 5 to 30 m, moving passer and receiver.
Gate: >= 95% of physically possible direct, lob and bounce passes are found. Prototype showed lob solutions rising from 1,252 to 11,193 when corrections went from 3 to 8.

S5. Evasion repairs
- Juke: share of the traction limit usable sideways = 0.6 + 0.4 x Juke. The sell adds 0.20 s x Juke to the tackler's reaction to the change of direction.
- Hurdle: knees and feet lift by (0.1 + 0.3 x Hurdle) x leg length at the top of the jump.
- Stiff arm: while the hand is planted on the tackler's upper body, the push keeps the trunks apart. Success = no torso or leg wrap for 0.50 s. A grip on the stiff arm itself is allowed.
- Truck: velocity error he can absorb in that collision x (1 + 0.6 x Truck). A tackler knocked past his own balance limit by the same collision cannot close a grip from it.
Gate: each success rate rises with its rating and is above zero at 0.7. Report the rates.

S6. Live wiring
- Live catching uses receive_path for hand placement and facing, fed by the athlete's own belief of the flight, never the true ball.
- Live tackling uses pursuit_path for the approach, fed by his own belief of the carrier.
- Delete the old live motors these replace. No second copy may exist only for tests.
- The passer's forecast of his receiver uses the same receiver model: he fuses every sighting of the flight, sees a watched ball at fixation precision, moves his hands and adjusts his run, with the Catching the passer believes he has. Remove the "one usable frame" shortcut.
Report believed against actual catch rate by distance and arc. Gate: within 5 points per cell with at least 200 passes.

S7. Rung N, then live labs
- Rung N again in full. Withdrawn: the acceleration crossover lead. Orderings within 1 ms count as equal.
- PL1 (live passing) at human scale. Gates: secured >= 90% of catchable passes; completion no more than 5 points below the rung N rate for the same distances and arcs. Report the mix of direct, lob and bounce.
- TL1 (live tackling). Gate: >= 75% of committed tackles succeed at even 0.7. Report starts with no commitment separately.
- Keeper table: same grid, at least 500 shots per cell, plus shot speeds of 20 and 27 m/s at 0.7. No gate. The goal stays 3 m.

DELIVER
Commit SHA; CTest totals; full pass/fail table beside CX-H's; S3 timings on both fixtures for CX-6R, CX-H and CX-H2; S4 found/possible counts by arc and distance; S5 rates by rating; PL1, TL1 and Keeper tables; changed lines of physical-v2.txt; replays in the CX-H format for every action, plus at least 12 PL1 and 12 TL1 plays with decision logs. No former team, player or people names in any new file. Python simulator untouched. Begin with the owner briefing.
