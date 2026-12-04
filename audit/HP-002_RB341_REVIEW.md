# HP-002 RB-3.41 review (Claude, lead reviewer, 4 Dec 2026)

Build: `codex/rb-3-41-parity` @ 38dc22f, on `claude/soak-actions` @ 5271537. Status: IMPLEMENTED and TESTED.
Nothing ACCEPTED.

## Independent checks
- Engine diff read in full (ladder.py, rules.py, substrate.py, handoff_block.py, soak/run.py). Both arms are
  opt-in switches (`catch_curve_anchored`, `catch_cutoff_4`); default behaviour is unchanged.
- C6A formula: `(400 + span x 0.5^3.6 x (f/0.5)^1.5) x (1 - miss^2)`. Equal to the baseline at Catching 0.70 for
  every miss. Codex put the 400 floor inside the miss factor; the baseline does the same, so the lead's shorthand was
  the imprecise one. Accepted as built.
- C6B: the cutoff exponent 4 also reaches the handoff security and the receiver-safe pass speed (inverted at 90%).
  Consistent.
- Per-game CSV re-aggregated independently: every stronger-team margin figure in the report reproduces exactly
  (C6A DEV +26.64 +/- 8.98, HOLDOUT -16.40 +/- 10.19; C6B DEV +21.73 +/- 13.19, HOLDOUT +1.20 +/- 18.30; G2a -4.62,
  G2b -19.88, G3a +9.62, G3b +8.75).
- Reference games re-run here (CPython 3.13.18, workbook 47b48af7..., Garvian Guardians vs Ala Apex seed 1), all
  exact:
  - FINAL2 on 38dc22f: 57-117, trace 06cf5d64f966... (unchanged from 5271537: the switches are inert when off)
  - FINAL2_C6A: 97-112, trace 01a2467d15f3..., digest 631b44f53cfc...
  - FINAL2_C6B: 41-117, trace 2abb81db2390..., digest f9f61a3eedb1...

## Reading the parity numbers
1. **The DEV baseline was an outlier.** Expected stronger-team margin for each pair = FINAL2 soak slope (4.61 per
   minutes-weighted OVR point) x the pair's soak-average strength gap. DEV pairs: expected +20.9, FINAL2 trial
   +1.8 (the stronger team lost 7 of 11). C6A gave +28.4 and C6B +23.6, both close to expectation, so the "+26.6"
   and "+21.7" are regression to the mean, not an effect. HOLDOUT: expected +21.9, FINAL2 +17.8, C6A +1.4,
   C6B +19.0. Pooled C6A residual against expectation over all 16 pairs: about -1 point.
2. **These games are not really paired.** A catch-curve change alters the first catch, and every random draw after
   it diverges, so each trial game is a fresh sample of the same matchup. The per-game spread of margin is about 30
   points, so 11-16 games give a standard error near 10 points. A realistic parity effect (slope 4.6 -> 3 on a 3-point
   gap is about 5 points) cannot be seen at this size, in either direction. The 210-game soak measures slope with
   SE 0.43 (residual SD 29.8), so two soaks separate slopes about 1.2 apart.
3. **Group neutralisation (Part A)** is under the same limit: only G2b (all non-catching technique to league mean)
   points somewhere (-19.9 +/- 11.1, 1.8 SE). Weak hint that throwing, handling and contact technique, not catching,
   is the larger amplifier on wide pairs. Not proof.

## KEEP rule
| Arm | Target (stronger margin) | Gated regressions > 2 SE | Other |
|---|---|---|---|
| C6A | not shown (noise) | none | drops +2.2; points, possessions, carry neutral |
| C6B | not shown (noise) | play clock +1.04 +/- 0.50 (DEV) | carry points -4.7, carry goals -0.67, points -6 |

Neither arm meets KEEP on these games; the target cannot be measured at this size. C6B also fails a gate and costs
carry scoring, so it is dropped. C6A is gate-clean and mechanically compresses the low end of the catch curve
(security at 55 m/s: <.60 3.6% -> 30%; .60-.69 60% -> 87%; .80+ 100% -> 99.8%), so it goes to the instrument that
can measure parity: a 210-game league soak on the same schedule as FINAL2 (slope SE 0.43 per soak).

## Decision
- C6A -> league soak (GitHub Actions run 47247629030, engine 38dc22f, dispatched 4 Dec 01:56 UTC). Judge on slope, games within 5, favourite win rates by gap, with all KEEP
  gates, against FINAL2 soak 47190760661.
- C6B -> dropped.
- Lesson for future parity trials: small paired sets cannot judge parity; use them for gates and mechanism only.

## C6A league soak result (run 47247629030, 210/210 games, all final, invariants passed)
Same balanced schedule as FINAL2 soak 47190760661; per team per game; change is per-game paired over the schedule
(the random streams still diverge, so the pairing only removes matchup variance).

| Measure | FINAL2 | C6A | Change |
|---|---:|---:|---:|
| Margin slope per OVR point | 4.61 +/- 0.43 | 4.05 +/- 0.46 | -0.56 +/- 0.63 |
| Median absolute margin | 27 | 27 | 0 |
| Games within 5 | 9.5% | 10.5% | +1.0 |
| Possessions | 120.0 | 118.8 | -1.25 +/- 0.62 |
| Interceptions | 27.1 | 27.0 | -0.14 +/- 0.34 |
| Out of bounds | 27.8 | 27.9 | +0.08 +/- 0.40 |
| Play clock | 5.77 | 6.09 | **+0.31 +/- 0.14 (regression, 2.2 SE)** |
| Attempt share | 35.7% | 34.8% | **-0.91 +/- 0.24 (regression, 3.8 SE)** |
| Drops | 11.2 | 12.2 | +0.99 +/- 0.25 |
| Points | 89.1 | 89.9 | +0.8 +/- 1.2 |

Favourite win rate by gap (FINAL2 / C6A): <1 52/57%, 1-2 61/52%, 2-3 71/75%, 3-5 63/64%, 5-7 100/97%, 7+ 92/78%.

**Verdict: C6A not kept.** The target (slope) moves the right way but within noise (0.9 SE), and two gated measures
regress beyond 2 SE (more play-clock turnovers, fewer possessions ending in an attempt), from the extra drops.
Catching is not the main parity amplifier, consistent with Part A (G2a about zero). FINAL2 stays the baseline.

Next parity step (for later, after DRILL v2): neutralisation at soak scale. One 210-game soak per rating group on
Actions (G2b non-catching technique first, the only Part A hint), since only soaks can measure slope.
