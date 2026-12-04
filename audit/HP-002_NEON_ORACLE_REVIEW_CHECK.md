# Check of Neon's ORACLE plan review against code (Claude, 4 Dec 2026; snapshot 66434d4)

Confirmed:
- cognition.py ~505-521: off-ball support aims at position_from_belief(ball x) + lead; off-ball defenders 'mark' a
  ball-relative point blended toward the carrier. No individual assignments, no routes.
- prism_core.py: ERROR_WIDTH = 0.75 (marked provisional), uniform noise value + s(2u-1), s = 0.75 x (1 - r).
- snapshot.restore() rejects a driver whose config differs (so plays must be runtime tactic slots, not config).
- harness.run(force=None) supported; formation.py has the port.receiver_designation tactic hook.

Corrected:
- "Use a 3-way hierarchical Archery menu to remove the max-of-9 bias": the menu is ALREADY hierarchical
  (blitz_archery.choose_groups: Disruption and Suppression each nominate from [abstain + targets], then Archery
  chooses among the nominees with fresh noise). The 31% off-ball share under D2-P comes from near-ties: with point-
  scale values (strike vs hold differences ~0.0-0.14) and noise +/-0.225 at 0.70, hold / suppression nominee /
  disruption nominee are close to a three-way coin flip. The fix is the error width in points, not the menu shape.
- "HAND carrier return gets worse from 0.40 to 1.00": 0.042 +/- 0.037 vs 0.016 +/- 0.048, within noise. The
  supported statement is that ratings do not separate.
- ERROR_WIDTH 0.12-0.18 points and off-ball Suppression +0.03-0.08 after assignments are estimates, not derived.
- Truncating rollouts at the first tackle needs a continuation table that includes tackle count (today's table is
  side x field band x restart/turnover only).

Adopted: plays layer with real assignments first; PRISM-execution payoffs for MENTOR with the hive mind as a
diagnostic; ablation ladder for PLURIBUS (PRISM -> zero noise -> shared intents -> full hive); league of frozen
generations with FINAL2 as anchor; 6-bucket x 4x4 prototype; truncated rollouts + successive halving; no further
DRILL carrier refits on the pre-plays engine; no parity tuning during MENTOR.
