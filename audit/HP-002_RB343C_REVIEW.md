# RB-3.43c tactics lab review (Claude, 5 Dec 2026)

Run 47547853253 (launch 484510c, BASE ZONE), 5,700 drives, zero R2/R3 violations, recomputed from raw.
Median teams, 10 ft generic Keeper, new snap/zone rules, tackle count 0, whole drive.

Pooled over the five open-field spots (S40, own 40, 50, opp 40, opp 30), points per drive, 1,000 drives per cell:
| Offence \ Defence | FREE | MAN | BASE ZONE |
|---|---:|---:|---:|
| FREE | 0.75 +/- 0.07 | 1.22 +/- 0.08 | 1.55 +/- 0.08 |
| VERT | 0.64 +/- 0.07 | 1.12 +/- 0.08 | 1.35 +/- 0.08 |
| BLOCK | 1.06 +/- 0.08 | 1.36 +/- 0.09 | 1.65 +/- 0.08 |
BLOCK is the best offence against every defence; FREE (swarm-the-ball) is the best defence against every
offence. The pure-strategy equilibrium is BLOCK vs FREE at about 1.06 points per drive. BASE ZONE concedes the
most: first-play tackle rate 8-35% and 21-50 m first-play gains (one MAN defender on the carrier, nine dropping).
Goal line (opp 20 / opp 10, man only): FREE, BLOCK and the defences are within noise of each other.

JET (opp 10): still about 50% interceptions with blocking from the snap. Completed shovels are effectively
handoffs (median 13 ms flight, 1.7 m); intercepted ones are slow lobs (median 1,058 ms flight, 7.1 m). The snap is
timed so the jet man is at the lane edge at snap initiation; the shovel is released about 1.06 s after the snap,
by which time he has run past the receiver, and the soft Touch pass hangs in the air. JET results are not a valid
test of the play yet: timing fix (RB-3.43d).
