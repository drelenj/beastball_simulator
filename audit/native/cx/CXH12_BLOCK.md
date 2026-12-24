# CX-H12 · Real routes and the man he cannot see

Base: claude/cxh11-final @ ab45dc0ad. This is your ec4bb6b18 plus one drill; no engine source changed. Branch codex/cxh-12.
Lead review: claude/hp002-audit:audit/native/cx/CXH11_LEAD_REVIEW.md

CX-H11 reproduces on unused starts 30000000 to 30090000: a 191, b 229, c 228 of 240.

THE PROBLEM
Your four PL3 cards are straight lines at 3 to 4.5 m/s, by runners already moving, against two defenders. I added CX_CARDS=real: standing start, playing speed, breaks (slant and go, out and dig, curl and post, two crossers), a man over each runner and one coming for the passer. 3v3.

Real cards, 32000000 to 32090000, 240 starts each:
 - Routes only (a): 96 intended catches from 120 throws, 80%.
 - Windows (b): 91 from 120, 76%. Paired against a: -2.1 points per start, plus or minus 4.8.
 - Windows and reads (c): 77 from 104, 74%. Paired: -7.9, plus or minus 8.3. Believed 88.7%.
With 0.5 s more before every window (CX_SLACK=0.5, 33000000 to 33040000, 120 each): b -0.8, c 0.0. So tight timing is not the explanation. No gain is shown outside the jogging cards.

WHAT I FOUND
1. The second read does not exist for him. Search builds its people only from memory.tracks. While he looked at read one, between 300 and 1500 ms, the second man had a pass option in 0 of 565 decisions. The play tells him where that man should be and nothing uses it. When the first read is poor he runs. On curl-post and cross-over, intended catches fell from 48 to 9 of 120; on the other two they rose from 48 to 68.
2. Breaks are run wide. The go is within 0.3 m of its spot. The dig and out miss by about 3 m, because the pace servo does not slow him before the cut.
3. The runner looks back at the passer from his first step to the end of the window. CX-H11 asked for his eyes as it opens. He cannot be reading the defender in front of him.
4. The readiness rates were fitted on jogging cards only, and claim 89% where 74 to 85% are caught. The H10 forecast is wrong the other way there, 56% against 80%.

DRILL LIMITS, MINE
 - The passer stands level with his receivers, 10 m either side, so both start at the edge of his sight. Put him 5 m behind the line, as a real passer is, and report both.
 - Nobody guards the space behind the rusher, so 20 to 35% of plays end with the passer running in. Add one deep defender: 3v4.
 - CX_SLACK moves whole routes and is for diagnosis only.

PART 1 · DRILL
Fix the limits above first and freeze the drill before touching the engine. Compute each route's earliest possible times from the assigned man's own motor, cuts included, then add a stated margin. Keep the jogging cards as a regression test only.

PART 2 · THE EXPECTED MAN
 - A passer who knows the play holds an expected place and time for every man on it, seen or not. Uncertainty grows with time since he was seen and with each break. A sighting replaces it.
 - The expected man enters the menu, so moving on to the next read has a value before he looks. Price that look honestly: turning time, sensing delay, the rush.
 - A throw to a man not seen recently is allowed only at the price its uncertainty gives.
 - The same belief for receivers about the passer and each other. Never for opponents.

PART 3 · RUN THE ROUTE
 - Plan speed into the break from his own braking and turning, so he reaches the window on time and in the right place.
 - His eyes come back in time to be ready as the window opens, computed from his own turning and sensing. Before that he reads the field ahead.

PART 4 · THE FORECAST
Refit on training starts across real cards, jogging cards and open play together. No completion labels. If one pair of rates cannot fit all three, find the missing cause and do not fit by drill.

GATES · unused seeds, paired
 - Real cards with the fixed drill, at least 960 starts: (c) against (a), points per start by the engine's own value of where the play ends, 95% interval above zero. Also report intended catches, throws, sacks, runs and turnovers
 - No single card loses more than 5 points of intended catches per start
 - Second read has an option in at least 95% of decisions where he is on the play
 - Route men not impeded and not already playing a ball: within 1 m and 0.3 s of the window in at least 90%, every route
 - Forecast within 10 points, overall and in each band with 40 or more throws, on real cards, jogging cards and open 3v2 separately
 - Hidden read order still invisible to defenders; decoy effect reported on real cards
 - Jogging cards, open 3v2, PL1, 960 standing, PL2, T2: no loss beyond 3 points; solo 400
 - TL1 and TL2S: within 5 points either way, or the cause shown
 - CPU, base and front: at most 1.25x

PRINCIPLE
Every receiver runs his route expecting the ball and threatens the defence. The passer expects each man to run it, and checks what he sees against that picture. No change to physics, throw error, ball, grip, voice or physical standards. No target completion rate. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
