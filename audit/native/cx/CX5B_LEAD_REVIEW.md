# CX-5B lead review (gait-relative balance, hand-fight noise, shared geometry)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-5b` @ 538d70f2 · spec part 3b v1.2 (aec5b0d78).

## Verdict
**Recommend ACCEPT** (with CX-5). Correct to spec; outputs reproduced. Performance is now the main project risk and gets its own block (CX-5C) while the lead writes part 3c.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 7/7 passed |
| Contact signatures | byte-identical to the delivery (14 lines); versus CX-5 only `balance` and `block` changed, `gait`, `push`, `hand_noise` added, as the block allowed |
| CX-4 perception signatures (`signature.txt`, `sight.csv`, `signals.csv`) | identical |
| Spec and rulebook copies on the branch | identical to `claude/hp002-audit` |
| Hand-noise and jitter constants | in the standards file as spec v1.2 (0.05/0.20; 0.02/0.06 s × λt) |
| Paired cost (old CX-5 library vs new, one local pair) | geometry 20.7 → 6.1 (spread), 17.2 → 5.7 (crowd); total 51.8 → 34.7 spread, 74.9 → 62.1 crowd µs per tick. Matches Codex within machine noise |

## Findings
1. **Balance now right.** 308 unopposed sprints, cuts and stops: no falls. The critical velocity error is identical at every speed (5.51 m/s at Balance 0.7, about 2.5 m/s in human terms), which is what a gait-relative test should give.
2. **Hand fight is now a contest.** Single action at parity: 47% held past 1.58 s with untuned forces, close to the 50% target. Repeated rips every 189 ms: 94% shed by 2 s. Real hold times need the hand-fight decisions of part 3c; calibration stays after CX-6.
3. **Performance (main risk).** Moving athletes, perception and contact only (no decisions, motor or physics yet): 35 µs per tick spread, 62 crowded. The 25 s gate over a 3,984 s elapsed match is about 6.3 µs per elapsed millisecond for the whole engine. At today's per-tick cost a match would take roughly 140–250 s, near Python's 245 s. Largest stages: occlusion 10 / 26 µs, capture 6 / 8, history 4 / 5, geometry 6, crowded resolution 10. The gate needs: per-tick cost cut (CX-5C), cheap dead-ball time, and adaptive stepping (after CX-6). Reported to the owner plainly.

## Next
CX-5C performance block in parallel with spec part 3c.

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026.
