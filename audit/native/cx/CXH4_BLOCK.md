CX-H4: THE OPEN-FIELD TACKLE (from the lead, Claude, 21 Dec 2026)
Base: codex/cxh3 fc3b4dbb. New branch: codex/cxh4.

LEAD REVIEW OF CX-H3: 13/13 CTests, TL1 and PL1 reproduced exactly, recommended for acceptance. The value layer works. I traced why 82 commitments give 11 tackles. Four blockers, in this order:
1. He runs at the carrier head-on, closing at about 14 m/s. A small sidestep leaves him 1 m wide. My CX-H3 braking rule was too weak.
2. engage is reset to now + delay at every decision, so in range his hands are released only 26% of the time.
3. Once released, he picks a wrap only 5 to 20% of the time; the rest is hit, punch or strip.
4. Every hold starts one-handed (0 of 27 two-handed), 287 N against 574 N or more, and is never upgraded.
Prototype: origin/claude/cxh3-lead-prototype (environment switches KM KC KT KS KE KW K2, point-mass model in audit/native/cx/h3/lead/t.c). It is a diagnosis, not a solution: best 17 tackles of 84. If you cannot reach it, this block is enough.

One commit per step, tests green at each. Do not tune a value to pass a gate. Report failures as failures. After EACH step run TL1 and report: closest gap, relative speed at that moment, time in range, share of it with hands released, share wrapping, plays with a hold, two-handed holds, tackles, and how plays ended.

W1. Match, then close (spec 3b v1.6)
Applies to Chase, Contain, Commit and Finish against the carrier.
- Match: wanted velocity = believed carrier velocity + gap x rate, capped at his top speed. In a point-mass model with our limits, rate 0.7 to 0.8 per second stops 99 to 100% of runners, full-speed interception 4%. In the engine 0.8 turns round too late and 0.4 mirrors him but gives up ground. So derive the rate per athlete: the largest rate at which HIS motor, as it really brakes, turns the hips and accelerates, still matches the carrier's velocity before the gap reaches one arm. Solve it by forward simulation of his own motor, or fit it once per rating and store the table.
- When the wanted velocity is opposite to his own, brake straight first, then turn. Measure real braking: replays show 4 to 6.5 m/s^2 where the standard allows about 7. Explain the difference.
- Close: inside one arm plus one step, trunk faces the man, closing speed 2 to 3 m/s relative to him.
- Gaze stays on the carrier the whole time. In replays it drifts off him after he is passed.

W2. Reach timer
A Finish on the same target keeps its first release time. A new decision may bring it forward, never postpone it. Same rule for Block and Shed if they share the timer.

W3. Choice of finish
Explain the values that make hit, punch and strip beat a wrap in open field. The cost of a failed strip or hit must be the carrier's breakaway value with this defender out of the play, not the value of the present spot. Fix the pricing, do not ban the options. Expected: wrap is the usual choice for the last defender; strips appear when a teammate is close.

W4. Two arms
Each arm aims at its own side of the trunk, so both arrive. When the second arrives during a one-handed hold, recompute quality and limit as two-handed. Report the overload time and the load at every lost hold.

W5. Open goal
29 of 84 plays end over the end line, mostly 3 to 8 m from the goal's centre, some with the defender 10 m away. Every heading that reaches the mouth is worth the full 7, so he never turns in time.
- The breakaway chance counts only paths he can turn onto from his present velocity before the end line.
- Equal chances are separated by time: subtract 0.02 points per second to score.
- Solo test again from x = 20, 40, 60, 80 m and y = 5, 20, 35, 50, 65 m, facing goal and facing sideways, 10 starts each. My earlier gate used only y = 35.

W6. Loft and bounce beliefs
Bounce believed 82.5%, completed 56.4%; loft 51.7% against 27.1%. Condition calibration on the time between the receiver's first usable sight after the last impact and arrival. Find which input of the forecast is wrong in the bad cells and fix that input. No correction factor on the final probability.

W7. Speed
First fixture 1.94 x CX-H2. Remove repeated flight integrations without changing the menu. Gate <= 1.3 x CX-H2.

GATES
- TL1, 84 even starts: a hold in >= 70% of starts; >= 60% of holds two-handed; >= 60% of committed tackles succeed; stalls 0; no exit over the end line when the defender is more than 5 m away.
- Tackling rating matters: tackle rate rises from 0.4 to 0.7 to 1.0, 84 starts each.
- Solo, 400 starts: >= 98% score, within 10% of the fastest possible time from that start.
- Bounce and loft calibration within 10 points, 100 or more throws each.
- Rung N: nothing that passed in CX-H3 may fail.

DELIVER
Commit SHA; CTest totals; the per-step TL1 table; W3 values for the six finishes in three example scenes; lost-hold table; solo table by x, y and facing; calibration table; timings; changed parameters; 16 TL1, 8 PL1 and 8 solo replays with decision logs. No former names. Python simulator untouched. Begin with the owner briefing.
