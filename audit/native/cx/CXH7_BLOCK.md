CX-H7: THROW TO A RUNNING MAN (from the lead, Claude, 22 Dec 2026)
Base: origin/claude/cxh6-final at 1ea107537. New branch: codex/cxh-7. One mechanic only.

CX-H6 REVIEW: your counts reproduce exactly, and you reported the failures straight. Both were mine.
1. The dodging runner added a flee push per defender, so a second defender also made him a harder dodger. He now shares one amount of caution among the men he sees (CX_SUMMED=1 restores the old drill). With that fixed, two defenders beat one in every cell on new seeds: +23.0, +24.0, +15.5 points.
2. My cover rule lowers live tackles: TL2S 653 against 691 of 1,008 and TL2 563 against 607, same seeds. It is withdrawn, so the engine is CX-H5 final again. Your drills, paired trials and traces stay.
The one expiry was the over-pushed scripted runner looping with both men chasing. Not an engine fault.

STEP 0. Push the base to codex/cxh-7 and get CI green on Linux and Windows.

THE PROBLEM
PL1: one passer, one receiver, no defender. 288 throws, four seed sets (200001, 210001, 240001, 250001 onward, 72 each):
  route 0, standing           64% caught, 66% believed
  route 1, running, no route  43% caught, 50% believed
  route 2, running a route    32% caught, 49% believed
On routes 1 and 2, 85 of the 120 misses hit the ground untouched and 33 hit his body first. At 5 m only 18 of 72 are caught on any route. Defenders are not the main cause: PL2 is 67 of 144 with one and 69 of 144 with two, against 133 of 288 with none.

STEP 1. SAY WHY FIRST
On 60 misses from routes 1 and 2 and 20 from 5 m, give for each:
- where the passer believed the receiver would be, where the ball came down, and where the receiver was. Split the miss into: lead error (receiver not where predicted), throw error (ball not where aimed), and pursuit error (reachable, but he did not get there).
- receiver's speed and trunk direction at release, when he first saw the ball, and when he first turned his run toward it.
- whether the call was heard, and the time he had.
- for 5 m throws: ball speed, flight time and time from sight to arrival.
Check the fixture too: runners start at half speed with the trunk facing the passer, so they begin by running backwards. If that causes the misses, say so.

STEP 2. FIX WHAT STEP 1 PROVES
One commit per cause, with PL1 by route and distance after each. What I expect, to be confirmed or rejected by step 1:
- the passer leads the man to a point he can reach at his own speed and turning, using his route when it is known.
- the receiver keeps running and turns head and trunk to the ball. He does not stop to wait for it.
- at 5 m he throws softer.
Beliefs only, no hidden state. No tuning of catch odds or throw error.

GATES (288 new throws; report by route and distance)
- Standing receiver no worse than the base, same seeds.
- Running receivers, routes 1 and 2 together: at least 60% caught, paired gain above zero at 95%.
- 5 m throws: at least 60% caught.
- Belief within 10 points of completion on each route.
- Calibration set (960 throws) no more than 3 points below the base. TL1, T2, solo and rung N unchanged. CPU first fixture <= 1.1 x base. No stall.
The 60% figures are my targets, not measurements of real sport. Report failures as failures.

REPORT ONLY
- PL2 with one and two defenders after the fix: caught, tackled, intercepted, loose, held too long.

DELIVER
Commit SHA; CI links; step 1 table and counts; PL1 per step by route and distance; beliefs; regression table; changed parameters; 12 PL1 and 8 PL2 replays with decision logs, misses included. Name the column for every number compared with an earlier build. Python simulator untouched. Begin with the owner briefing.
