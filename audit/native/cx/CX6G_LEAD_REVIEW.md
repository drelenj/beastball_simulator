# CX-6G lead review (PRISM 0 audit, catching decomposition, fusion, chains, lunge)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6g` @ 46b2aea1 · part 3a v1.2 and part 3d v1.1 written after this review.

## Verdict
**Recommend ACCEPT.** The decomposition answered the question cleanly: with perfect beliefs the catch motor puts both palms in the window on 98.5% of reachable passes, so the motor is sound and perception was the main fault. Ballistic fusion cut receiver path error in the final 100 ms from 0.62 to 0.24 m and the Keeper's from 0.48 to 0.20 m; K1 saves 203 → 416 of 910; live save rate 40% (top of the owner's band). The 18-skill audit, lunge, precision laws and chained plans are in.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision and contact signatures byte-identical; no Python files changed.

## What still fails, and the new gates
1. **Unopposed passing is still about 2%** (P1 89 of 4,704). Three causes visible in the tables: (a) the ball meets the receiver's body first in about half the short passes (279 of 588 at 5 m) because passes are aimed at the body centre and hands meet the ball at the body rather than out along its path; (b) perception of a watched ball is about three times noisier than a human catcher's at the catch (0.24 m vs about 7 cm scaled); (c) hands still late on long passes (median margin −42 to −46 ms at 25–40 m). Part 3d v1.1 sets the perfect form (aim at the catch point; hands to the earliest reachable point on the incoming path in front of the body); part 3a v1.2 adds fixation precision solved against the human anchor. **New gate (lead, behavioural):** unopposed, warned receivers facing the passer, 5–20 m, ratings 0.7: completion ≥ 80%.
2. **Head incidents rose again** (opponent 89 → 180, flagrant 65 → 112, teammate 98 → 309), led by standing (97 opponent) and prone (40) struck players. **New gate before the rules engine:** in D10, opponent flagrant incidents ≤ 0.1 per play and teammate head incidents ≤ 0.2 per play, reached by avoidance, technique and servoing fixes, never by loosening detection.
3. **Live receivers** were on reachable paths for only 1 of 6 passes.
4. Windows decision costs exceed three limits; carried to the performance block with the carrier.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
