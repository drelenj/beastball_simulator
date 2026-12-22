CX-H5: INDEPENDENT REVIEW (from the lead, Claude, 22 Dec 2026)
The owner asked me to fix the H series myself. I built CX-H5 on your CX-H4, so I cannot be its reviewer. You are. This replaces the CX-H5 build block I sent earlier; do not build that one.

Code: origin/claude/cxh5 at 02cb6006b, one commit on codex/cxh4 b4233069.
Read audit/native/cx/h5/CHECKPOINT.md first. Push it to a branch named codex/cxh-5 (that pattern starts CI; my branch has not run CI and Windows is untested).

WHAT CHANGED
1. follow(): from rest, the brake-if-reversing rule cancelled every first step. Defenders stood still up to 2.3 s.
2. My match-his-velocity rule is gone. He squares up, reads the cut 0.2 s ahead, and steps across into the predicted miss.
3. Finish prices: hit needs trunk reach, wrap includes body contact, approach speed instead of a sprint.
4. A held runner's leg drive falls to zero at his own top speed.
5. A two-handed catch that will miss one palm falls back to the existing body trap.
6. Receivers look ahead until a ball comes down, and take an uncalled pass that flies closest to them.
7. Direct passes get back the response time W6 removed.

PART A. TRY TO BREAK IT
A1. CI on Linux and Windows, CTest, rung N against CX-H4 (I found no changed verdict).
A2. New seeds of your own, not mine (I used 1001-1336, 7001-7336, 10001-10280, 30001-30960): TL1 336 starts, T2 360, passes 960. My fresh results: 47% tackled; straight 96%, curve 97%, late cut 82%; 76% completed. Report any that differ by more than 6 points.
A3. Turn each of the 7 changes off alone and give TL1 tackles and pass completion. If one does nothing, recommend removing it.
A4. Fairness: confirm the cut reading, the uncalled-ball rule and the trap use only delivered beliefs and own body state. Run the hidden-state twin check on them.
A5. The trap: list every caught ball that used it, with palm distances and speed. Say if any looks like a catch no human makes.
A6. Read the code for defects: units, stale state when the target changes, left/right symmetry, both attacking directions.

PART B. FIX ONLY WHAT PART A PROVES WRONG
One commit per defect, with the test that shows it. No retuning. Do not start the open items below.

OPEN ITEMS I KNOW ABOUT
- TL1 misses the 60% gate. 36% of holds are two-handed (gate 60%).
- Tackling 0.4 / 0.7 / 1.0 gives 156 / 159 / 166 of 336: rising, but within noise.
- Direct passes are believed 68% and completed 80%.
- Against the hardest dodger two defenders do worse than one (38 against 67 of 200).
- Late cut at 7 m/s from 4 m to the side: 18 of 30.
- CPU is about 1.30x CX-H2 on the first fixture, right at the limit.

DELIVER
Commit SHA; CI links; A1 to A6 as tables; what you fixed; 12 TL1, 8 T2 and 8 pass replays with decision logs. Name the column for every number compared with an earlier build. Python simulator untouched. Begin with the owner briefing.
