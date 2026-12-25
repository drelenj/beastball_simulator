# CX-H13 · Cover the route, cut like an athlete

Base: claude/cxh12-final @ 6900b3f6b. This is your 3f448c4a5 plus two drill logs; no engine source changed. Branch codex/cxh-13.
Lead review: claude/hp002-audit:audit/native/cx/CXH12_LEAD_REVIEW.md

CX-H12 reproduces. Your card fixture, 240 unused starts at 50000000 to 50090000: a 130 and c 177 intended catches.

THE SCORE GATE WAS MY MISTAKE
It stopped a play at the catch and followed a run to the goal line. CX_PLAY_ON=1 now follows both to the whistle. Same 240 starts, value per start by the engine:
 - H12 a to H12 c: +1.24, plus or minus 0.56. The gate you failed would pass.
 - But H12 a is worse than H11 a (your 5cc887062): -0.70, plus or minus 0.44, catches 177 to 130.
 - H11 a to H12 c: +0.54, plus or minus 0.55. Catches 177 to 177.
So windows and reads have not yet beaten the older engine with routes alone. From here, compare with a frozen build as well as the same-build control.

WHAT I FOUND
1. DEFENCE. 153 of 181 catches (either team-mate) ran on to a goal. At the throw, the deep man was moving toward the line in 91 of 98 cases, median 5.4 m/s, and the man meant for the passer was usually marking a receiver. On slant-go no defender was goal side at the catch in any of 22. Cause: defence.cpp marks a point one cadence ahead of where the man is now, at most an arm's length goal side. It never allows for where he can be by the time the defender has turned.
2. CUTS. The schedule and the motor stop dead at every corner. With the same limits at rating 0.7 (top 8.50, brake 7.05, side 7.85), a rounded cut passing within 0.5 m of the corner gets there much sooner:
   slant 2.06 s against 3.22; out 2.05 against 3.11; dig 2.98 against 4.03; post 2.72 against 4.04; curl 2.78 against 3.60; long cross 2.97 against 4.23; short cross 2.04 against 3.24.
   Lowest speed 5 to 7 m/s, except the curl, which really does stop. I counted arrival within 0.5 m of the window.
3. READS. The slow cuts put the slant's window after the go's, so the first read opens second. On curl-post and cross-over the first read got 0 of 114 throws. He throws at about 1.1 to 1.4 s, long before any window opens.
4. FORECAST. In arm a he believed 49% and 130 of 200 throws were caught. Men on known routes without windows are now underpriced, and he keeps the ball.

PART 1 · CUTS
 - Choose the speed into each corner from the angle, his own braking and side limits, and how far he may stray from the corner. Sharp turns nearly stop, shallow ones barely slow. Use the same solver for the timetable and the motor.
 - Recompute every card. Order the reads by the time their windows open, and say which man the concept is for separately.

PART 2 · COVER, ALONE FIRST
 - New lab CV1: one receiver on a known route to the drill, one defender who does not know it, no ball. Go, slant, out, dig, curl, post. Start cushions 1, 3 and 6 m, both sides.
 - A covering defender keeps the place from which he can still answer the most dangerous thing his man can do next: going past him. That comes from both men's speed, turning and his own reaction, as he believes them. No fixed cushion.
 - Report separation when the window opens, goal-side share, and who wins by route. Report against his own ratings at 0.5, 0.7 and 0.9.

PART 3 · A CALL FOR THE DEFENCE
 - The same shared-plan idea as the offence. Assignment.responsibility already exists. Give PL3 a call: one man on each receiver, one deep, one to rush the passer. Deep means nobody gets behind him. He leaves that job only for a ball in the air or a man who is past the others.
 - The offence does not know the call. Extend the hidden-information twin to it.

PART 4 · FORECAST
Refit after Parts 1 to 3, with arm a included in training. No completion labels.

ORDER
CV1 must work before Part 3. Do not tune the offence to the new defence in this block.

GATES · unused seeds, paired, CX_PLAY_ON=1, 960 starts where not stated
 - Breaking routes: within 1 m and 0.3 s of the window in 90% with the passer holding the ball, and each timetable within 10% of the solver's best time plus the stated margin
 - Slant, crosses and post keep at least half their speed through the cut in CV1 with nobody near
 - CV1: goal-side share at the window up against the current defender, 95% interval above zero, on go and post from 3 and 6 m
 - PL3 with the call against no call: goals after a catch down, interval below zero. Report catches, throws, sacks and runs
 - PL3 c against a, and c against frozen H11 a: points and catches per start. Report, no pass mark
 - First read is thrown to on every card, or the reason shown
 - Forecast within 10 points overall and per band of 40 or more throws, arm a included
 - Jogging cards, open 3v2, PL1, 960 standing, PL2: a change over 3 points must be shown to come from better cover, not worse passing. TL1, TL2S, T2 within 5 points. Solo 400
 - CPU, base and front: at most 1.25x

PRINCIPLE
Every receiver runs his route expecting the ball and threatens the defence. The defence must be worth threatening. No change to physics, throw error, ball, grip, voice or physical standards. No target completion or scoring rate. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
