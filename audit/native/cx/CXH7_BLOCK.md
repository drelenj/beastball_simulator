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

CX-H7 CORRECTION 1 (22 Dec 2026). Overrides the block above where they differ. The owner's rule: a passer does not throw to a receiver. He throws a ball to a place, with an arc and a speed, and means a receiver to meet it somewhere along its path.

A. WHAT THE ENGINE DOES NOW
Search::passes offers four aim points per receiver, every one derived from that man: where he is, where he is projected, space, and a led point. Each is set at his shoulder height. Search::deliver then prices his catch mainly at that end point, allowing for time along the ray, while opponents are checked along the whole flight. The receiver already looks for a meeting anywhere on the path. Confirm this reading first; correct me if it is wrong.

B. STEP 1, CHANGED QUESTION
For each miss do not ask only where the passer thought the man would be. Ask:
- Was there any point on the ball's actual path, between his lowest and highest legal catch, that he could have reached in time? Give the spare time or shortfall at the best such point.
- Was there one on the intended path, before throw error?
- What place, arc and speed, legal for this passer at that instant, would have given him the most spare time?
Classes: bad choice (a better throw existed), throw error, receiver did not take a meeting that was there, no good throw existed.

C. STEP 2, CHANGED DESIGN
- The passer's option is a throw: place, arc, speed and release time. The receiver is who he expects to meet it.
- Add places that come from the field, not only from the man: points ahead along the receiver's believed run and to either side that he can reach, on the ground side away from believed opponents. Keep the count small and reuse the existing pruning.
- Value of a throw: along the catchable part of the flight, compare the receiver's believed arrival with the ball's and with each opponent's. Take his best meeting, with its own catch speed, height and direction. Do not add up several chances to catch the same ball.
- Whoever meets it best may take it. If a second team-mate can meet the same ball, count him only where the first cannot.
- A firm ball to a standing man is the same case with a short path.
- The receiver uses the same path reasoning from his own sightings, and may meet the ball earlier or later than the passer meant.
Beliefs only, no hidden state.

D. GATES
Unchanged, plus: report the spare time at the best meeting for caught and missed throws, and the share of throws whose best meeting was not at the aimed point.
