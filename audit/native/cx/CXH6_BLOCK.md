CX-H6: TWO DEFENDERS, ONE JOB EACH (from the lead, Claude, 22 Dec 2026)
Base: origin/claude/cxh5-final at 1b9d54660 (your codex/cxh-5 1aef7b1b2 plus four commits of mine). New branch: codex/cxh-6. One mechanic only.

YOUR CX-H5 REVIEW: reproduced exactly, all four repairs kept. Good work. I traced the three clock expiries you flagged:
1. The runner had been tackled and never landed. A hurdle cued during the fall set Takeoff, and Takeoff and falling each suspended the other. Falling now ends any evasive move.
2. Separately, runners clear of everyone circled in front of the goal: 55 of 679 scoring runs took over 16 s. Judgement error (about 0.1) exceeded the cost of waiting. From a 0.9 chance all plain paths to the mouth now share one error (race_certain). Now 0 of 685.
3. Your strike reset left steps taken from a chase with no aiming error, so Tackling hardly applied. They now draw the Tackling error, and I changed your probe to require a fresh error instead of none. On untouched seeds tackles are 149 / 173 / 190 of 336 at 0.4 / 0.7 / 1.0.

STEP 0. CHECK MY FOUR COMMITS
Push the base to codex/cxh-6, get CI green on Linux and Windows, and read the four commits. Report defects before building on them.

THE PROBLEM
Dodging lab, tackles of 200:           w=0.5   w=1   w=2
  one defender                          134    101    56
  two defenders                         170    116    39
  two who only acted independently      178    151    96   (1 - miss x miss)
Two defenders do worse than two strangers would, and at w=2 worse than one man.

STEP 1. SAY WHY FIRST
Trace 20 two-defender losses at w=1 and 20 at w=2. For each: distance between the defenders, the angle between them seen from the runner, who committed first, whether both committed within 0.5 s, whether one blocked or hit the other, and which side the runner escaped. Give counts. If the cause is not what step 2 assumes, stop and report.

STEP 2. DIVIDE THE WORK
Each defender decides from his own delivered beliefs. No shared mind and no hidden state. A heard call may inform him; silence must still work.
- First man: the one who believes he reaches the runner soonest. He tackles as in CX-H5.
- Second man: he does not run at the runner. He takes the escape the first man leaves open: goal-side, on the far side of the first man, close enough to reach the runner's cut as it happens. Price this from the existing breakaway race with the first man's tackle chance included; do not script a formation.
- When the first man is beaten, falls or loses his grip, the second becomes first at once.
- Tie: both believe they are first. The one nearer the goal takes the second job. If beliefs differ, both may go; that is a fair mistake.
- With more than two defenders the same rule applies to the best two. The others keep their jobs.

STEP 3. OPEN PLAY
Add a TL2 rung: live carrier, one ball, two defenders. First defender as TL1; second 8 m deeper, 0 or 10 m to the side. 336 starts. Report how every play ended.

GATES
- Dodging lab, two defenders, 200 new seeds per cell: at least the independent figure, 178 / 151 / 96.
- TL2: at least 1 - (1 - p) squared, where p is TL1's tackle rate on the same number of new seeds.
- TL1, T2, passes and solo within 6 points of the base on the same seeds. Rung N verdicts unchanged. CPU first fixture <= 1.1 x base.
- No stall or clock expiry anywhere.
No retuning of tackle, grip or catch values. Report failures as failures.

REPORT ONLY
- Defenders colliding with each other, per 100 plays.
- Share of plays where both committed at once.
- TL1 with the second arm: 28% of holds are two-handed. Tell me what stops the second arm (reach, side, late, trunk turned). Do not fix it here.

DELIVER
Commit SHA; CI links; step 0 findings; step 1 counts; dodging and TL2 tables; regression table; changed parameters; 12 dodging and 12 TL2 replays with decision logs, losses included. Name the column for every number compared with an earlier build. Python simulator untouched. Begin with the owner briefing.

CX-H6 CORRECTION 1 (22 Dec 2026). Overrides the block above where they differ.

A. DRILL NAMES
TL2 already exists in ladder.hpp (two defenders level, one arm span either side). Leave it unchanged and report it too, 336 starts. Name the new staggered drill TL2S: first defender as TL1 (10 to 40 m ahead, no side offset); second 8 m deeper, half the starts at 0 m and half at 10 m to the side, left and right equally. Ratings 0.70.

B. THE 1 - (1 - p) SQUARED GATES ARE WITHDRAWN
The owner is right: that formula describes a runner beating one defender twice in separate duels. Two defenders act on him at the same time. Do not tune toward 178 / 151 / 96 or toward 1 - (1 - p) squared. Quote them only as a reference line.

C. NEW GATES
- Pair every start: the same runner, first defender and seed, once with the second defender and once without.
- Two defenders tackle more than one in every dodging cell and in TL2S, and the 95% interval of the paired difference is above zero.
- Mean metres gained is lower with two than with one in every cell.
- The regression, CPU and no-stall gates in the block stay.

D. MEASURE WHAT THE SECOND MAN DOES
For each cell, with and without him:
- First defender's tackle rate. Does his presence make the first man's job easier?
- Second defender's tackle rate, split by whether the first man had already missed.
- Runner: metres gained, average forward speed, time until first contact, share of plays where he turns back or is forced out of bounds.
- Tackles where both defenders had hold of him.
Report how large the effect is. Do not aim for a size.
