# CX-H10 · Passing in open play

Base: claude/cxh9-final @ e1dda6a37. Branch codex/cxh-10.
Lead review: claude/hp002-audit:audit/native/cx/CXH9_LEAD_REVIEW.md

CX-H9 reproduces: PL1 267/288, and 261/288 on unused starts. Part 0 is done. I changed two things on top.

A. Reverted a7af3c261 for a lone carrier. It caused the whole TL1 rise. Undoing only that line gives 179 against 230 at 920000 and 161 against 218 at 1020000. Goals fell from 299 to 215 of 672 with it on. Carriers ran into tackles; defenders did not improve.
B. A team-mate who heard the pass called to another man who will probably reach it now leaves it (Search::contest, mate). Same launches, open 3v2: intended catches 89 to 103 of 202, and 78 to 96 of 201 on unused starts. PL2 210 to 233 of 288.

PART 1 · REVIEW THE BASE
1. Get CI green. Reproduce the figures above.
2. Attack B. Check it uses only words he heard and tracks he holds, that he goes again when the named man will miss, and that he then runs somewhere useful. Extend it to a pass he did not hear called, if evidence supports it.
3. Rule for every later block: when a drill outside the block moves by more than 5 points in either direction, find the cause before reporting a pass. A better number for one side can be the other side getting worse.

PART 2 · THE FORECAST IN OPEN PLAY
Believed 84%, caught 49% over 403 throws, and nearly flat: 80 to 85% at every distance. It cannot tell a good throw from a bad one.
- Compare each term with what happened on identical launches: response, reach, height, hands, defender. Name the terms that fail.
- In 60 of 403 throws the intended man never tries. Classify why. Price what the passer could know, fix what the receiver should do.
- Separate defender effects: first touch, body contact, forced path change.
- Report calibration in bands of belief, not only the mean.

PART 3 · WHICH THROW HE CHOOSES
320 of 403 open throws travel 20 m or more. After Part 2, list for each throw the best shorter option and the value it was given. Find whether honest forecasts alone change the mix. No bonus or penalty for distance or arc.

PART 4 · FREE RUNNER AT 5 m
88 to 72 of 96 in H9. Find which H9 commit did it, by undoing one at a time, and repair it.

PRINCIPLE
A passer throws to a place, and one man is meant to meet the ball on its path. No change to physics, throw error, ball, grip or physical standards. No target completion rate.

GATES · unused seeds, paired against this base
 - Open 3v2, at least 480 starts: believed within 10 points of caught, overall and in each belief band with 40 or more throws
 - Open 3v2 intended catches: no loss beyond 3 points; report team catches, loose balls and interceptions
 - PL1 free 5 m: paired gain, 95% interval above zero
 - Other PL1 cells pooled, 960 standing passes, PL2, T2: no loss beyond 3 points; solo 400
 - TL1 and TL2S: within 5 points either way, or the cause shown
 - CPU, base and front: at most 1.25x

Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
