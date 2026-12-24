# CX-H11 · The receiver knows the ball is coming

Base: codex/cxh-10 @ d3e2a2595, unchanged. Branch codex/cxh-11.
Lead review: claude/hp002-audit:audit/native/cx/CXH10_LEAD_REVIEW.md

CX-H10 reproduces on starts neither of us had used. Open 3v2, 240 starts: believed 48.3%, caught 46.9%. PL1 268/288. PL2 228 to 244 of 288. Standing 920 to 924 of 960. TL1, TL2S, T2 and solo identical to the base. Your failed band is real: 20 to 30% was caught 1 of 15 and 4 of 28 on my two banks.

THE FINDING
Forecasts are honest now. Receivers are the limit, and the largest single cause I found is not knowing the ball is coming. Your build, open 3v2, 576 starts at 22000000 to 22230000:
 - Call heard before release or during flight: 178 of 284 caught (63%).
 - Not heard: 44 of 179 (25%).
 - Same starts with every call audible (rules only: hearing_m 200, hear_edge 1): 322 of 470 against 222 of 463. Paired +17.4 points per start, 95% interval 13.1 to 21.6. Untouched balls 145 to 73. Throws of 30 m or more 44 of 100 to 71 of 90.
Voice stops at 18 m, and most open throws travel further. A real receiver looks back and reads the passer's arm.

DO NOT REPEAT
I tried having the passer expect an uncalled runner at full stride. It cost 8.0 points per start on known routes and 13.4 when applied to all. Withdrawn. Pricing the change of path at decision time also added nothing.

PART 1 · READ THE THROWING MOTION
 - A receiver whose own camera shows the passer's upper body during the loading and throwing motion learns that a throw is coming and roughly where the passer faces. Use existing visibility, sensor delay and noise. No aim point, no clock, no named target.
 - He judges the chance it is for him from that direction, his own line and the team-mates he can see. He can be wrong. Let existing mental ratings set how early and how well he reads it.
 - What he does with it: get his eyes to the ball early and hold a line he can adjust from. He must not stop his route on a guess.
 - Opponents get the same evidence by the same rules. No offence-only sense.
 - The voice call stays as it is. Do not change its range, loudness or timing.

PART 2 · LOOK BACK
 - Measure when each receiver looks at the passer before release. If a route never brings his eyes back, price the look against the running it costs. No fixed look times.

PART 3 · THE PASSER
 - He forecasts whether his man knows, by voice or by sight, from what he can see. Refit the two presentation rates on training starts afterwards. No completion labels.

PART 4 · TEAM CATCHES
 - Team catches fell 432 to 414 on your 960 starts and 105 to 97 on my 240. Separate fewer throws from the other man leaving balls he would have caught. Repair it if the leaving rule is the cause.

PRINCIPLE
A passer throws to a place, and one man is meant to meet the ball on its path. No change to physics, throw error, ball, grip or physical standards. +17 is a ceiling for perfect knowledge, not a target.

GATES · unused seeds, paired against this base
 - Open 3v2, at least 960 starts: intended catches per start, 95% interval above zero
 - Team catches per start: no loss
 - Believed within 10 points of caught, overall and in each band with 40 or more throws, including 20 to 30%
 - Report defender effects: interceptions, first touches, tackles before the throw, with the defenders' cue on and off
 - PL1, 960 standing passes, PL2, T2: no loss beyond 3 points; solo 400
 - TL1 and TL2S: within 5 points either way, or the cause shown
 - CPU, base and front: at most 1.25x
 - A test that a receiver who cannot see the passer gets no cue, and that hidden-world changes do not alter it

Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
