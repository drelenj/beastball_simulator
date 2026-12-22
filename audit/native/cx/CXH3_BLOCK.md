CX-H3: KNOW WHERE THE GOAL IS, AND FINISH THE TACKLE (from the lead, Claude, 21 Dec 2026)
Base: codex/cxh2 1a6ebb45. New branch: codex/cxh3.

LEAD REVIEW OF CX-H2: 13/13 CTests, PL1 and TL1 reproduced exactly, recommended for acceptance. The live failures start in the decision layer the lead specified. Watch the TL1 plays, not only the rate: of 84 starts, 49 stall for the full 30 s, 25 run out of bounds, 0 score.
- epv-v1.txt was fitted on the old Python game. At 20 s left it says x = 75 m is worth 1.48 and x = 95 m 0.77, so carriers stop short of the goal. expectations-v1.txt adds jumps of up to 0.83 between neighbouring bins.
- Nobody judges "can he reach the goal before anyone stops him?".
- Judgement noise (SD 0.15 at 0.7) is larger than the gaps between options (0.01 to 0.05).
Prototype: origin/claude/cxh2-lead-prototype (breakaway in menu.cpp and defence.cpp; variant scripts and table in audit/native/cx/h2/lead). With it: 50 goals, 2 stalls, commitment in 71 of 84 starts instead of 43. Reference only. If you cannot reach it, this block is enough.

One commit per step, tests green at each. Do not tune a value to pass a gate. Report failures as failures. Every ladder table must state how plays ended: goal, tackle, out by side line, out by end line, stall, loose.

V1. Value table
Replace epv-v1.txt with first-principles start values, file epv-v2.txt, marked PROVISIONAL. Remove the per-bin corrections and review loose-v1.txt for the same defect.
  D = hypot(100 - x, 0.6 x lateral offset); G(x, count) = 5.2 x exp(-D / 38) x {1, 0.75, 0.48}[count], x 0.93 for scrimmage phases
  low clock (5 s or less): x exp(-(100 - x) / 45)
  P = min(0.95, G / 4.6); net = G - [P x G(40 m start) + (1 - P) x G(opponent's start at this spot)]
Test: value never falls as x grows at equal offset, count, clock and phase, and never rises as the clock runs down.

V2. Breakaway judgement (spec 3c v1.8), one function for both teams
Line from the runner to the nearest point inside the goal mouth. At 8 points on it: runner arrival time; for each perceived opponent, margin = distance he can travel by then + his reach - his distance to the point; meeting chance = Phi(margin / (track SD + 5% of range + 0.3 m)). Chance = product over opponents of (1 - 0.8 x his best meeting chance) x Phi((time left - arrival) / 0.5 s). Beliefs only, never truth.
- Carry value = chance x 7 + (1 - chance) x table value at the option's end point.
- Defender: every option against the carrier is worth the negative of that, with himself where the option puts him after the look-ahead and his teammates where they are believed to be.
- Contain goes to the earliest point on the line he reaches first.
- pursuit_path looks ahead until the first interception, up to 4 s, not 0.9 s.
Judgement noise coefficient 0.5 -> 0.2.

V3. The tackle approach
Prototype failure: closest approach median 1.0 m, 48 of 67 inside 1.2 m, defender still at 7.3 m/s, and in 50 of 67 he was marking, not finishing.
- Early decision: when the believed time to contact is shorter than the time to his next decision plus his response time, he decides now.
- Arrive under control: approach speed is limited so that he can still match the carrier's possible sideways cut: sideways distance the carrier can gain in (sense + response) + time to contact must stay within reach plus what the defender can cover. Compute it from both athletes' limits; no fixed breakdown distance.
- Any option whose target is the carrier turns into a Finish when he comes inside reach plus one step. Marking an opponent who has the ball is not a legal final state.
- Report closest approach, closing speed and the active option at that moment.

V4. Passing: find the gap between belief and result
Take 200 live throws (direct and bounce, 5 to 20 m). Replay each with the same launch under: (a) as played; (b) receiver told the true flight; (c) receiver on the forecast's nominal path; (d) thrower noise removed. Report which step loses the ball, by arc. Then fix the largest one. Passers believe 78% on bounce passes and complete 35%, so check the forecast's model of the bounce and of the receiver's first sight of the ball before anything else. Bounce search: raise 87.5% to 95%.

V5. Evasion
Juke, spin and stiff arm do not change with rating, and truck never works. For each, show the quantity its rating changes at the moment of contact at 0.4, 0.7 and 1.0. If it does not change, the law is not wired; fix the wiring. If it changes and the outcome does not, report the margin it needed.

GATES
- TL1, 84 even starts: stalls 0; out by side line <= 5; >= 60% of committed tackles succeed; commitment in >= 80% of starts.
- 1v0: a carrier alone from 20, 40, 60 and 80 m, 50 starts each: scores by carry >= 98%, within 10% of the fastest possible time.
- PL1: secured >= 80% of reachable passes; believed within 10 points of actual for each arc with 100 or more throws.
- Rung N: no action that passed in CX-H2 may fail.
- Speed: first fixture <= 1.5 x CX-H2; report the second.

DELIVER
Commit SHA; CTest totals; the TL1 and PL1 endings beside CX-H2's; V3 approach table; V4 table of losses; V5 quantities; 1v0 table; changed parameters; 12 TL1, 12 PL1 and 8 1v0 replays with decision logs in the usual JSON. No former names. Python simulator untouched. Begin with the owner briefing.
