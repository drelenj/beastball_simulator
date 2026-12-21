# CX-6R lead review (rung N repairs)

Lead: Claude · 21 Dec 2026 · delivery `codex/cx-6r` @ dc6beebc. Spec 3b v1.5, 3c v1.7 and BUILD_LADDER amended after this review.

## Verdict
**Recommend ACCEPT.** The two fundamentals are certified in a vacuum: catchable in-air passes 92.9% secured (36,622/39,412), scripted tackles 144/144, hip, thigh and ankle wraps 84/84 each, diving ankle 63/63. Avoidance, opportunity handoffs, throw precision and the even block pass. Rung N: 348 PASS, 15 FAIL, 137 NOT POSSIBLE. Open: four evasion moves, contact-time ordering within 0.5 ms, resisted sheds, single-throw window rows.

## Independent verification (lead workspace, 2 cores)
CTest 9/9; `certify.py` exit 0 with the same table; `report.py --gate` exit 0; decision signature byte-identical; no Python, reference or workbook files changed. 177 clips loaded into the lead viewer.

## Lead findings
1. **The certified skills are not in the game.** `receive_path` (hand placement) and `pursuit_path` (cut-off run) are called only from `engine/tests/nulla`. Live catching and tackling still use the old motors. PL1 is 54/107 before and after. TL1 rose at even 0.7 from 23/56 to 28/56 through the contact changes only.
2. **Passers badly underrate their receivers.** Standing receiver, direct pass, best in-air option in the P1 price log against the certified bank (all throws, misses included):

   | Distance | Believed catch | Certified |
   |---|---:|---:|
   | 5 m | 71.5% | 97.6% |
   | 10 m | 57.9% | 96.7% |
   | 15 m | 39.2% | 87.2% |
   | 20 m | 22.3% | 65.9% |

   `Search::deliver` conditions the receiver on "one usable frame", a single corrected look, from before ballistic fusion (3a v1.1). A pass he expects to be dropped is priced as a loose ball he may lose, so slower floor-reaching throws win (Codex's finding: a smaller modelled loose-ball loss).
3. **PL1 as played:** 92 of 107 releases were planned to reach the floor; they were believed 36% catchable and 53% were caught. 38 of 53 losses hit the receiver's body first.
4. **TL1 even 0.7, 84 starts:** 28 tackles, 27 with no commitment, 17 missed on the approach.
5. **PL1's 90% completion gate was unreachable** (lead error): thrower error alone makes 27% of direct 20 m throws uncatchable. Replaced in BUILD_LADDER.
6. **Evasion:** Juke's rating only preserved speed, Truck and Stiff Arm could not win a matched collision. Lead table defects; repaired in 3b v1.5.
7. The ball-jar law produced no loose ball in 144 groundings, consistent with a rare event. Its live rate is still unmeasured.

## Next
CX-6S: wire the certified skills into live play, correct the pass forecast, rerun PL1 and TL1.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
