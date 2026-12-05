# RB-3.43d lab review (Claude, 5 Dec 2026)

Run 47556148165 (lab revision d05a057), 5,700 drives, recomputed from raw.

Correction of the lead's RB-3.43d finding 1: rulebook quotas count spending, so the all-zero ledger meant FULL
budgets, not empty ones. The Archers had freeze points but never shot because the budget shadow price, evaluated
one minute into period 1 with the rest of the period ahead, made every strike look worse than holding. Codex's fix
gives the lab Archer a one-drive horizon (the shorter of match clock, play clock and scene horizon), i.e. he prices
his budget as if this drive were his last. Result: the defending Archer averages 0.74 arrows and 0.32 freezes per
drive (0.19 carrier, 0.13 off-ball; 0.13 freeze-caused turnovers), about 3.7x the full-game rate (about 0.20 arrows
and 0.085 freezes per possession). The two lab runs therefore bracket the Archer: run 47547853253 = Archer holds
(as real Archers do early in a period), run 47556148165 = Archer spends freely (as at the end of a period).

Pooled open field (S40, own 40, 50, opp 40, opp 30), points per drive, Archer active:
| Offence \ Defence | FREE | MAN | BASE ZONE |
|---|---:|---:|---:|
| FREE | 0.56 +/- 0.06 | 1.12 +/- 0.08 | 1.24 +/- 0.08 |
| VERT | 0.52 +/- 0.06 | 1.01 +/- 0.08 | 1.14 +/- 0.08 |
| BLOCK | 0.80 +/- 0.07 | 1.20 +/- 0.08 | 1.29 +/- 0.08 |
Same ordering as without the Archer: BLOCK best offence, FREE best defence; equilibrium BLOCK vs FREE at 0.80
(was 1.06 without the Archer). The Archer costs every offence 0.1-0.3 points per drive.

Goal line, opp 10 (Archer active): JET 1.14 +/- 0.17 (FREE def) and 1.17 +/- 0.18 (MAN) vs FREE offence 0.71 / 0.67
and BLOCK 0.67 / 0.84. All 200 JET exchanges completed (handoffs). JET is the best goal-line play tested, by about
0.3-0.45 points per drive (about 2 SE). Opp 20: VERT is worst (0.85-0.91); FREE and BLOCK 1.47-1.78.
