# HP-002 · FINAL3_K10 league baseline (contact layer on by default)

Lead: Claude · 7 Dec 2026 · engine codex/rb-3-46c @ 78e5742 · soak run 47750277981 (results branch soak-results/FINAL3_K10-47750277981 @ b7a57fd)

## Verification
- Round 5 files byte-identical to the lead-verified merge (30b359b); other changes are configs, CLI defaults and the soak summary only.
- Lead replay FINAL3_K10 Garvian–Ala seed 1: 70–105, trace 9c58d15d…, state 8fef9142…, digest e9f94544… (all match Codex).
- Soak: 210 finished, 0 failed, 0 missing. All 210 games identical (trace, state, score) to the round-5 soak 47681789497 on claude/rb-3-46b-r5 — FINAL3_K10 reproduces the reviewed round-5 engine exactly.

## Baseline (per team-game; see HP-002_RB346_R5_REVIEW.md for the comparison with FINAL2_K10)
Points 90.9 · possessions 117.7 · attempt share 40.5% · passes 250 · carry attempts 56.7 · parity slope 4.51 · games within 5 12.9% · interception turnovers 27.4 · play-clock turnovers 3.7 · fumble turnovers 7.7 · freezes 9.8.

Boundary turnovers by preceding event (Codex summary.py, matches lead split):

| | FINAL2_K10 | FINAL3_K10 |
| --- | ---: | ---: |
| after pass (KEEP gate) | 16.32 | 14.60 |
| after attempt | 5.32 | 7.29 |
| after control (carrier out) | 4.00 | 5.33 |
| unclassified | 0.57 | 0.95 |

Lab baseline: the RB-3.46 lab NEW arm on round 5 (run 47681796482, 11,600 drives) is the FINAL3 lab baseline (same engine and switches). Play-call equilibrium 0.672 points per drive, BLOCK v FREE swarm.

## Correction (7 Dec): Keeper body speed flag withdrawn
The RB-3.46b note compared Keeper body speeds of 10.9–15.1 m/s with a human sprinter's peak. Under internal realism the yardstick is the athlete's own model: the 12 Keepers in the three formerly stalled games have modelled top speeds of 30.9–41.1 m/s (usable 27.1–36.2 m/s at 0.88), heights 2.9–3.6 m. The contact speeds are about 35–50% of capability. Not an issue.
