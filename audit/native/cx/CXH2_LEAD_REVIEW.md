# CX-H2 lead review

Lead: Claude · 21 Dec 2026 · delivery `codex/cxh2` @ 1a6ebb452.

## Verdict
**Recommend ACCEPT** as IMPLEMENTED and TESTED with open failures. The body, hands, ball, speed and search work is sound. The live failures come mainly from the decision layer, which the lead specified, not from this delivery.

## Verification (lead workspace)
CTest 13/13. TL1 and PL1 `drill.csv` byte-identical. CI green per Codex; not rechecked. The Keeper, calibration and second speed tables were read, not rerun.

## Findings
1. **The value table teaches the wrong game.** `epv-v1.txt` and the per-bin corrections in `expectations-v1.txt` were fitted on the old Python simulator. At count 0 and 20 s left: x = 20 m -0.11, 40 m -0.17, 60 m 0.47, 75 m 1.48, 85 m 0.95, 95 m 0.77. Moving from 75 m to 95 m, toward a 7-point carry, loses value.
2. **Nobody judges a clear run.** A carrier looks 0.9 s ahead and then reads the table. A defender aims at where the carrier will be in 0.3 s; his worth is a set of hand formulas. Neither asks whether the runner can be cut off before the goal.
3. **Judgement noise swamps the choice.** SD 0.15 points at rating 0.7 (lead default) against gaps of 0.01 to 0.05 between options.
4. TL1, 84 one-on-one starts, one change at a time:

   | Variant | Goals | Tackles | Stalls to the drive clock | Out of bounds | Starts with a commitment |
   |---|---:|---:|---:|---:|---:|
   | as delivered | 0 | 10 | 49 | 25 | 43 |
   | noise removed | 0 | 19 | 65 | 0 | 42 |
   | sensible table | 23 | 1 | 0 | 60 | 2 |
   | breakaway judgement, old table | 51 | 0 | 2 | 31 | 41 |
   | breakaway + sensible table | 52 | 4 | 0 | 28 | 60 |
   | breakaway + sensible table + noise 0.1 | 50 | 0 | 2 | 32 | 71 |

5. **Tacklers sprint past.** In the last variant 67 committed starts miss on the approach. Closest approach: median 1.0 m, 48 of 67 inside 1.2 m, defender at 7.3 m/s, and in 50 of 67 he was still marking, not finishing.
6. **Passing** is not explained by this. PL1 completions stay at 20 or fall to 13 with the new table and less noise. 46 of 66 throws are bounce passes believed 78% and completed 35%.
7. **Lead error, owned:** CX-6R's TL1 already showed 258 of 756 stalls, 256 out of bounds and 4 goals. The lead reported only the tackle share. Every ladder report now includes how each play ended.

## Next
CX-H3. Prototype: `claude/cxh2-lead-prototype`.

## Acceptance
ACCEPTED by DreLen, 23 Dec 2026 (CX-H through CX-H8).
