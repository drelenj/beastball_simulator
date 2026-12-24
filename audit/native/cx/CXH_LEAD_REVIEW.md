# CX-H lead review (human conversion)

Lead: Claude · 21 Dec 2026 · delivery `codex/cxh` @ 2e6cbe24a.

## Verdict
**Recommend ACCEPT.** The conversion does what was asked and reports its failures honestly. Both headline problems have causes the lead has found and prototyped. Neither is a flaw in the human standard's laws.

## Independent verification (lead workspace, 2 cores)
CTest 13/13. `air.csv`, `runs.csv`, `flights.csv` and `anchors.csv` byte-identical to the delivery. CI green on Linux and Windows. No Python simulator file changed. Slowdown reproduced: 153.9 s per simulated minute. H1's 18 comparisons were read, not rerun.

## Findings
1. **Catching, 81.2%: the arms are too thick and the hand window too small.** All body segments share one radius, 84 mm. The larger real ball then hits a 17 cm forearm before the hands close. The window is the lead's spec error (standard v1.0 section 6). One change at a time, same throws:

   | Variant | Secured / catchable | Forearm first |
   |---|---:|---:|
   | as delivered | 81.2% | 15.3% |
   | old-proportion ball (157 mm) | 88.8% | 7.8% |
   | corrected hand window only | 88.0% | 8.7% |
   | real limb thickness only | 93.4% | 3.6% |
   | both | **94.9%** (98.3 / 95.4 / 93.3 / 91.9 at 5 / 10 / 15 / 20 m) | 2.4% |

   Drag and spin made no difference (81.5% without air). With both changes the full table is 328 PASS, 15 FAIL. Scripted tackles stay 144/144 and even blocks near 50%. The standing ankle wrap breaks (13/39) because its script aimed at the thick ankle.
2. **The 52x slowdown is one switch.** Four fast paths test `flight.magnus`, once a setting that was zero and now the lift limit, which is never zero, so they are always off. Spinning flights also step at 1 ms. `lanes.hpp:126` still uses `material.drag` without the drag coefficient; that bug was hidden because its path was off. Prototype `claude/cxh-lead-prototype` @ 01f61f04e: 3.07 s per simulated minute (CX-6R 3.06), 4,620/4,620 choices identical, 12/12 CTests without the Python binding, flight error mean 0.13 mm, worst 6.3 mm.
3. **The speed fixture never tests passing.** Teammates stand level with the carrier, outside his view. With receivers 4-14 m ahead, 20 simulated seconds take 2.1 s in CX-6R, 173 s in CX-H and 9.6 s in the prototype, with 1,540/1,540 choices identical. The remaining cost is about 4.6x CX-6R.
4. **Lobs mostly fail to be found.** Three aiming corrections were enough without air drag. In the scene above the carrier found 1,252 lob solutions with 3 corrections, 7,970 with 5 and 11,193 with 8. The first guess ignores drag. Passers currently cannot see most of their lobs.
5. **Uncatchable passes, 60% at 20 m,** overstate the problem: the receiver in this bank runs a fixed line and may not adjust his feet. The live passing lab is the real test.
6. **Keeper.** Rerun with real limbs, saves at 0.7 on a 3 m goal are 7 / 11 / 42 / 69% at 5 / 10 / 15 / 20 m (delivered 10 / 17 / 49 / 71). With 118 shots per cell the error is up to 9 points either way. No goal ruling yet: defenders, shot choice and real shot distances are missing.
7. **Evasion:** hurdle, stiff arm and truck escape 0 of 36; the 3b v1.5 repairs were never built (they were in CX-6S).
8. The certified catch and pursuit motors are still called only from tests.

## Next
CX-H2: real limbs and hand windows, speed, aiming, evasion, then live wiring of catching and tackling. It absorbs CX-6S.

## Acceptance
ACCEPTED by DreLen, 23 Dec 2026 (CX-H through CX-H8).
