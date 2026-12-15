# PC6 decision audit

Garvian–Ala seeds 1–4. The probe verified scores, hashes, digests and the entire play-call log against 50b. Units are metres, seconds and metres per second. Distributions are nearest sample P10 / P50 / P90. A dash means no observations. Repeated decisions in one play are counted separately.

## Pressure and endings

Strict means TTC below release. Extra counts cases that only trip the old added interval when there is no candidate. Forced counts the union of pressure and late flags, even if a freeze also fired. Late includes the quick limit. Exit is the actual branch label. Infinite TTCs are counted but omitted from finite percentiles.

| Card | Calls | Decisions | TTC | ∞ | Release | TTC minus release | Strict | Extra | Late | Forced | Exit | Ends |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mesh | 4 | 8 | 2.95 / 4.06 / 7.22 | 5 | 0.24 / 0.24 / 0.25 | 2.70 / 3.81 / 6.97 | 0 | 0 | 1 | 1 | 1 | release 4 |
| Orbit | 5 | 28 | 0.00 / 3.04 / 10.30 | 0 | 0.23 / 0.24 / 0.25 | -0.24 / 2.78 / 10.06 | 5 | 0 | 0 | 5 | 6 | release 4, timeout 1 |
| Stick | 8 | 23 | 0.00 / 3.81 / 13.21 | 0 | 0.24 / 0.24 / 0.25 | -0.24 / 3.56 / 12.97 | 6 | 0 | 8 | 8 | 12 | dead_ball 1, release 7 |
| Dagger | 5 | 7 | 7.70 / 8.92 / 10.11 | 0 | 0.21 / 0.23 / 0.23 | 7.47 / 8.69 / 9.88 | 0 | 1 | 0 | 1 | 2 | loose 1, release 4 |
| Flood | 5 | 43 | 0.00 / 1.12 / 14.22 | 0 | 0.23 / 0.23 / 0.25 | -0.23 / 0.89 / 13.97 | 9 | 0 | 0 | 9 | 43 | dead_ball 2, timeout 3 |
| Return | 6 | 31 | 0.66 / 5.64 / 10.02 | 0 | 0.23 / 0.25 / 0.25 | 0.41 / 5.39 / 9.78 | 2 | 1 | 0 | 3 | 15 | release 5, timeout 1 |
| Switch | 2 | 6 | 0.62 / 0.85 / 9.13 | 0 | 0.23 / 0.25 / 0.25 | 0.39 / 0.59 / 8.87 | 0 | 0 | 0 | 0 | 2 | release 2 |
| Leak | 7 | 72 | 0.32 / 1.99 / 9.28 | 0 | 0.24 / 0.25 / 0.26 | 0.07 / 1.74 / 9.03 | 5 | 0 | 0 | 5 | 72 | dead_ball 1, release 1, timeout 5 |
| Divide | 5 | 49 | 0.00 / 1.09 / 7.71 | 0 | 0.24 / 0.26 / 0.26 | -0.24 / 0.85 / 7.45 | 10 | 3 | 0 | 13 | 22 | loose 1, release 1, timeout 3 |
| Wheel | 5 | 18 | 0.75 / 2.69 / 22.89 | 0 | 0.23 / 0.25 / 0.26 | 0.50 / 2.43 / 22.66 | 0 | 0 | 0 | 0 | 4 | release 5 |
| Wedge | 6 | 41 | 0.43 / 2.76 / 9.81 | 0 | 0.23 / 0.24 / 0.25 | 0.19 / 2.53 / 9.58 | 2 | 0 | 0 | 2 | 10 | release 4, timeout 2 |
| Sweep | 1 | 11 | 1.14 / 2.71 / 13.10 | 0 | 0.26 / 0.26 / 0.26 | 0.88 / 2.46 / 12.85 | 0 | 0 | 0 | 0 | 0 | release 1 |
| Seam | 5 | 47 | 0.00 / 1.51 / 8.19 | 0 | 0.23 / 0.25 / 0.26 | -0.26 / 1.25 / 7.96 | 15 | 0 | 0 | 15 | 20 | release 2, timeout 3 |
| Mirror | 5 | 9 | 2.69 / 5.30 / 10.02 | 0 | 0.23 / 0.24 / 0.26 | 2.43 / 5.04 / 9.78 | 0 | 0 | 0 | 0 | 2 | release 5 |
| Sail | 5 | 22 | 0.00 / 1.63 / 8.76 | 0 | 0.24 / 0.25 / 0.26 | -0.24 / 1.37 / 8.52 | 5 | 0 | 0 | 5 | 21 | dead_ball 1, loose 1, loss 1, release 2 |
| Glance | 8 | 78 | 0.44 / 1.78 / 9.60 | 2 | 0.23 / 0.25 / 0.25 | 0.19 / 1.54 / 9.37 | 8 | 0 | 47 | 47 | 49 | dead_ball 3, timeout 5 |
| Scissors | 5 | 31 | 0.41 / 2.26 / 9.66 | 0 | 0.24 / 0.24 / 0.25 | 0.15 / 2.00 / 9.42 | 3 | 0 | 21 | 21 | 29 | dead_ball 1, release 2, timeout 2 |
| Screen | 4 | 41 | 0.66 / 2.27 / 8.90 | 0 | 0.23 / 0.25 / 0.26 | 0.40 / 2.01 / 8.67 | 0 | 0 | 0 | 0 | 13 | dead_ball 1, timeout 3 |
| Power | 5 | 60 | 0.04 / 1.34 / 18.68 | 0 | 0.24 / 0.25 / 0.26 | -0.22 / 1.08 / 18.45 | 9 | 1 | 0 | 10 | 24 | timeout 5 |
| Boot | 5 | 10 | 7.84 / 10.19 / 21.07 | 1 | 0.23 / 0.25 / 0.26 | 7.59 / 9.95 / 20.81 | 0 | 0 | 0 | 0 | 0 | release 5 |
| Channel | 3 | 3 | 8.91 / 10.10 / 28.69 | 0 | 0.23 / 0.24 / 0.24 | 8.67 / 9.86 / 28.46 | 0 | 0 | 0 | 0 | 3 | release 3 |
| Relay | 2 | 3 | 2.20 / 5.55 / 10.45 | 0 | 0.21 / 0.24 / 0.24 | 1.96 / 5.31 / 10.23 | 0 | 0 | 0 | 0 | 1 | release 2 |

## PC6 predicates in evaluation order

True counts the complete predicate before forced exits and pass, lane or exchange checks. Selected counts the target label even if also reachable by an exit. A scan or protect decision is not the first target. Role subsets with zero decisions remain visible. Width numbers are carry actions. The fallback list follows the predicates.

| Card | Handler | Branch | Action | Predicate | True | N | Selected |
|---|---|---|---|---|---|---|---|
| Mesh | R | first | A | `not (follows(3, 'F', 'A') and follows(8, 'A', 'F')) and trail(3, 'A')` | 1 | 8 | 1 |
| Mesh | R | first | F | `not (follows(3, 'F', 'A') and follows(8, 'A', 'F')) and 3 in marks and (not trail(3, 'A'))` | 2 | 8 | 2 |
| Mesh | R | counter | 0 | `(follows(3, 'F', 'A') and follows(8, 'A', 'F'))` | 0 | 8 | 0 |
| Orbit | R | first | give | `not kept and closes(8) and (not out(8))` | 2 | 28 | 0 |
| Orbit | R | counter | A | `kept and closes(3)` | 6 | 28 | 3 |
| Orbit | R | first | 5 | `True` | 28 | 28 | 19 |
| Stick | R | first | B | `out(4)` | 10 | 23 | 2 |
| Stick | R | first | C | `inside(5, 'C')` | 15 | 23 | 5 |
| Stick | R | counter | 5 | `True` | 23 | 23 | 4 |
| Dagger | R | first | D | `deep(5) and trail(6, 'D') and (seen.get('D', (0,))[0] >= 11)` | 0 | 7 | 0 |
| Dagger | R | counter | B | `inside(6, 'D')` | 5 | 7 | 4 |
| Dagger | R | exit_ | 21 | `inside(6, 'D')` | 5 | 7 | 1 |
| Flood | R | first | D | `closes(6)` | 5 | 5 | 0 |
| Flood | R | first | E | `deep(6)` | 0 | 5 | 0 |
| Flood | R | first | C | `5 in marks and trail(5, 'C')` | 0 | 5 | 0 |
| Flood | S | first | J | `True` | 38 | 38 | 0 |
| Return | R | first | give | `not kept and trail(4, 'B') and closes(8)` | 0 | 31 | 0 |
| Return | R | counter | H | `closes(11)` | 2 | 31 | 4 |
| Return | R | first | J | `kept and 'J' in seen and (seen['J'][2] < 0)` | 2 | 31 | 0 |
| Return | R | first | 5 | `not kept` | 6 | 31 | 6 |
| Switch | R | first | D | `follows(6, 'C', 'D') and (not follows(5, 'D', 'C'))` | 0 | 6 | 0 |
| Switch | R | first | C | `inside(6, 'D') and (not follows(5, 'D', 'C'))` | 0 | 6 | 0 |
| Switch | R | counter | 5 | `True` | 6 | 6 | 4 |
| Leak | R | first | J | `deep(10) and deep(11) and (age >= step)` | 6 | 72 | 0 |
| Leak | R | counter | H | `closes(11)` | 11 | 72 | 0 |
| Leak | R | exit_ | 15 | `True` | 72 | 72 | 55 |
| Divide | R | first | 8 | `inside(3, 'A')` | 27 | 49 | 15 |
| Divide | R | first | 12 | `out(4)` | 15 | 49 | 6 |
| Wheel | R | first | F | `follows(8, 'G', 'F') and seen.get('F', (0, 0))[1] <= -18` | 0 | 18 | 0 |
| Wheel | R | first | G | `deep(8)` | 8 | 18 | 5 |
| Wheel | R | counter | 5 | `True` | 18 | 18 | 9 |
| Wedge | R | first | 5 | `out(3)` | 16 | 41 | 6 |
| Wedge | R | first | 7 | `closes(1)` | 22 | 41 | 13 |
| Sweep | R | first | give | `not kept and 8 in marks and (marks[8][1] > 0) and closes(9)` | 0 | 11 | 0 |
| Sweep | R | counter | E | `kept and closes(3)` | 3 | 11 | 1 |
| Sweep | R | first | 5 | `True` | 11 | 11 | 10 |
| Seam | R | first | D | `trail(6, 'D') and (deep(7) or deep(8) or deep(11))` | 0 | 47 | 0 |
| Seam | R | first | E | `closes(6)` | 26 | 47 | 0 |
| Seam | R | counter | 5 | `True` | 47 | 47 | 27 |
| Mirror | R | first | H | `inside(10, 'H')` | 5 | 9 | 5 |
| Mirror | R | first | B | `10 in marks and (not inside(10, 'H')) and (age >= step)` | 0 | 9 | 0 |
| Mirror | R | exit_ | 5 | `age >= step` | 4 | 9 | 2 |
| Sail | R | first | C | `deep(6)` | 1 | 6 | 0 |
| Sail | R | first | D | `closes(6)` | 2 | 6 | 1 |
| Sail | R | first | E | `True` | 6 | 6 | 0 |
| Sail | S | first | J | `True` | 16 | 16 | 0 |
| Glance | R | first | give | `not kept and closes(9)` | 3 | 78 | 0 |
| Glance | R | first | J | `kept and (not inside(11, 'J'))` | 61 | 78 | 0 |
| Glance | R | counter if kept else first | 5 | `True` | 78 | 78 | 60 |
| Scissors | R | first | D | `age >= step and follows(6, 'C', 'D') and (not follows(5, 'D', 'C'))` | 13 | 31 | 2 |
| Scissors | R | first | F | `step <= age <= QUICK_WINDOW_MS and follows(8, 'E', 'F')` | 0 | 31 | 0 |
| Scissors | R | exit_ | 20 | `age >= step` | 31 | 31 | 16 |
| Screen | R | first | F | `deep(8)` | 6 | 36 | 1 |
| Screen | R | first | 14 | `closes(8)` | 22 | 36 | 22 |
| Screen | F | exit_ | S | `closes(7) or inside(7, 'F')` | 4 | 5 | 0 |
| Power | R | first | 18 | `inside(4, 'B')` | 25 | 60 | 16 |
| Power | R | first | 20 | `out(6)` | 21 | 60 | 13 |
| Power | R | counter | G | `seen.get('G', (0, -1))[1] >= 0` | 1 | 60 | 0 |
| Boot | R | first | give | `not kept and (not (follows(3, 'A', 'R') and follows(9, 'A', 'R'))) and (2 in marks) and (marks[2][3] > 0)` | 1 | 10 | 0 |
| Boot | R | counter | C | `kept and closes(4)` | 2 | 10 | 2 |
| Boot | R | first | B | `kept and (not closes(4))` | 3 | 10 | 3 |
| Boot | R | first | 14 | `not kept` | 5 | 10 | 5 |
| Channel | R | first | 19 | `channel and inside(5, 'C') and out(6)` | 0 | 3 | 0 |
| Channel | R | first | E | `closes(6)` | 2 | 3 | 0 |
| Channel | R | exit_ | B | `not channel` | 3 | 3 | 3 |
| Relay | R | first | B | `trail(4, 'B')` | 0 | 3 | 0 |
| Relay | R | counter | A | `True` | 3 | 3 | 2 |
| Relay | B | first | E | `closes(6)` | 0 | 0 | 0 |
| Relay | B | first | D | `deep(6)` | 0 | 0 | 0 |

## False predicates and actual marks

One row per referenced defender on a false compound predicate. A false conjunction need not fail every component. Missing counts absent defender tracks. Truth x and y are depth from scrimmage and offset from midfield toward strength. Velocities use the same axes. Positive gaps pass the elementary test before negation. Trail is runner depth minus mark depth (tie passes). Inside is runner absolute width minus mark absolute width. Follows is distance to second minus distance to first. Deep, closes and out are signed speeds away from scrimmage, toward scrimmage and laterally outward. The final two special tests use strong width and velocity toward strength.

| Card | Role | Action | No. | False | Missing | True x | True y | True vx | True vy | Threshold margins |
|---|---|---|---|---|---|---|---|---|---|---|
| Mesh | R | A | 3 | 7 | 5 | 15.49 / 19.45 / 20.69 | 3.93 / 4.97 / 5.00 | -5.28 / -2.05 / 0.00 | -0.63 / -0.01 / 0.35 | followsFA -2.09 / -0.10 / 2.34, trailA -21.58 / -20.42 / -15.40 |
| Mesh | R | A | 8 | 7 | 5 | 20.50 / 21.00 / 21.00 | -5.01 / -5.00 / -5.00 | 0.00 / 0.00 / 0.00 | 0.00 / -0.00 / -0.00 | followsAF -5.21 / -2.53 / -2.16 |
| Mesh | R | F | 3 | 6 | 5 | 15.49 / 19.45 / 20.69 | -0.01 / 4.67 / 5.00 | -8.56 / -4.23 / 0.00 | -3.15 / -0.01 / -0.00 | followsFA -2.09 / -0.10 / 2.34, trailA -22.00 / -21.43 / -18.20 |
| Mesh | R | F | 8 | 6 | 5 | 20.55 / 21.00 / 21.00 | -10.83 / -5.00 / -5.00 | 0.00 / 0.00 / 0.00 | -0.00 / -0.00 / -0.00 | followsAF -4.45 / -2.53 / -2.16 |
| Mesh | R | 0 | 3 | 8 | 5 | 15.49 / 20.50 / 20.69 | -0.01 / 4.97 / 5.00 | -5.28 / -0.13 / 0.00 | -0.63 / 0.00 / 0.35 | followsFA -2.09 / 0.08 / 2.34 |
| Mesh | R | 0 | 8 | 8 | 5 | 20.50 / 21.00 / 21.00 | -10.83 / -5.00 / -5.00 | 0.00 / 0.00 / 0.12 | 0.00 / -0.00 / -0.00 | followsAF -5.21 / -2.53 / -2.16 |
| Orbit | R | give | 8 | 26 | 4 | 4.18 / 5.50 / 15.54 | -6.28 / -4.63 / 18.98 | -7.26 / -1.09 / -0.00 | -6.93 / -0.36 / 0.00 | closes -0.17 / 1.00 / 7.23, out -6.93 / -0.00 / 0.81 |
| Orbit | R | A | 3 | 22 | 4 | 5.50 / 5.50 / 21.00 | 5.00 / 19.24 / 19.24 | -0.02 / -0.00 / -0.00 | -0.19 / -0.00 / -0.00 | closes -0.00 / 0.00 / 0.02 |
| Stick | R | B | 4 | 13 | 10 | 0.85 / 6.00 / 21.00 | 12.73 / 13.00 / 14.90 | -6.92 / -1.51 / 0.00 | -1.79 / -0.00 / 2.85 | out -1.79 / -0.00 / 2.85 |
| Stick | R | C | 5 | 8 | 6 | -1.40 / 5.88 / 7.66 | 21.00 / 32.46 / 37.24 | -0.23 / 2.30 / 5.08 | 0.00 / 2.43 / 8.68 | insideC 0.01 / 3.23 / 7.67 |
| Dagger | R | D | 5 | 7 | 3 | 5.50 / 5.56 / 5.89 | 13.78 / 14.98 / 20.87 | -1.01 / -0.00 / 0.53 | -0.95 / 0.00 / 1.24 | deep -1.01 / -0.00 / 0.53 |
| Dagger | R | D | 6 | 7 | 1 | 5.50 / 5.92 / 9.11 | 19.47 / 25.39 / 29.86 | -3.07 / -0.62 / 0.00 | -1.30 / -0.00 / 1.31 | trailD -9.49 / -6.87 / -6.48 |
| Dagger | R | B | 6 | 2 | 1 | 5.50 / 5.50 / 5.92 | 19.27 / 19.27 / 29.87 | -0.74 / -0.74 / 0.00 | -1.24 / -1.24 / -0.00 | insideD 0.13 / 0.13 / 10.73 |
| Dagger | R | 21 | 6 | 2 | 1 | 5.50 / 5.50 / 5.92 | 19.27 / 19.27 / 29.87 | -0.74 / -0.74 / 0.00 | -1.24 / -1.24 / -0.00 | insideD 0.13 / 0.13 / 10.73 |
| Flood | R | E | 6 | 5 | 0 | 5.50 / 5.95 / 21.00 | 9.51 / 29.88 / 30.00 | -0.48 / -0.00 / 0.01 | -1.34 / -1.08 / 0.00 | deep -0.48 / -0.00 / 0.01 |
| Flood | R | C | 5 | 5 | 2 | 5.50 / 6.00 / 21.00 | 0.49 / 27.00 / 27.00 | -0.01 / -0.00 / 0.00 | -0.00 / 0.00 / 0.00 | trailC -22.00 / -6.95 / -6.50 |
| Return | R | give | 4 | 31 | 20 | -1.86 / 5.13 / 6.10 | -25.97 / 11.82 / 13.10 | -3.65 / -0.01 / 2.68 | -1.50 / -0.00 / 9.15 | trailB -13.08 / -12.38 / -7.35 |
| Return | R | give | 8 | 31 | 15 | 3.99 / 5.50 / 6.33 | -35.25 / -6.33 / -4.99 | -0.27 / -0.00 / 3.79 | -3.12 / 0.00 / 1.00 | closes -3.79 / 0.00 / 0.27 |
| Return | R | H | 11 | 29 | 16 | 4.68 / 5.76 / 15.00 | -44.89 / -37.21 / -30.84 | -0.46 / 0.00 / 1.76 | -0.41 / 0.00 / 8.42 | closes -1.76 / -0.00 / 0.46 |
| Switch | R | D | 5 | 6 | 2 | 15.05 / 15.21 / 15.81 | 8.73 / 8.79 / 9.08 | -1.68 / -0.20 / 0.60 | -0.67 / -0.31 / 0.82 | followsDC -3.14 / -2.81 / 0.77 |
| Switch | R | D | 6 | 6 | 4 | 5.50 / 5.53 / 5.54 | 11.93 / 15.11 / 16.20 | -0.01 / 0.02 / 0.05 | -1.01 / 1.74 / 3.91 | followsCD -5.56 / 1.04 / 2.45 |
| Switch | R | C | 5 | 6 | 2 | 15.05 / 15.21 / 15.81 | 8.73 / 8.79 / 9.08 | -1.68 / -0.20 / 0.60 | -0.67 / -0.31 / 0.82 | followsDC -3.14 / -2.81 / 0.77 |
| Switch | R | C | 6 | 6 | 4 | 5.50 / 5.53 / 5.54 | 11.93 / 15.11 / 16.20 | -0.01 / 0.02 / 0.05 | -1.01 / 1.74 / 3.91 | insideD 3.55 / 8.56 / 12.17 |
| Leak | R | J | 10 | 66 | 35 | 3.93 / 7.95 / 24.22 | -32.85 / -24.64 / -11.36 | -3.71 / 1.22 / 11.69 | -7.11 / -1.10 / 2.93 | deep -3.71 / 1.22 / 11.69 |
| Leak | R | J | 11 | 66 | 48 | 1.52 / 6.03 / 19.40 | -33.37 / -27.00 / -17.19 | -3.99 / 0.13 / 7.51 | -5.56 / 0.19 / 8.93 | deep -3.99 / 0.13 / 7.51 |
| Leak | R | H | 11 | 61 | 48 | 1.52 / 6.58 / 19.40 | -33.33 / -27.59 / -18.81 | -4.41 / 0.27 / 7.83 | -4.16 / 0.73 / 9.16 | closes -7.83 / -0.27 / 4.41 |
| Divide | R | 8 | 3 | 22 | 6 | -1.01 / 4.67 / 6.00 | 5.74 / 7.39 / 10.17 | -5.14 / -0.49 / 4.52 | -3.06 / -0.50 / 3.32 | insideA -3.58 / -1.01 / 0.39 |
| Divide | R | 12 | 4 | 34 | 8 | -0.48 / 4.40 / 6.00 | 11.13 / 13.51 / 14.00 | -4.59 / -0.00 / 3.19 | -1.55 / -0.00 / 0.43 | out -1.55 / -0.00 / 0.43 |
| Wheel | R | F | 8 | 18 | 4 | 1.03 / 5.82 / 14.60 | -18.29 / -9.46 / -5.99 | -3.98 / 0.05 / 9.88 | -9.58 / 0.18 / 3.20 | followsGF -5.38 / -1.54 / 6.56 |
| Wheel | R | G | 8 | 10 | 4 | 0.57 / 5.08 / 6.58 | -11.21 / -9.46 / -5.52 | -5.25 / -1.33 / 4.12 | -9.62 / -1.43 / 1.51 | deep -5.25 / -1.33 / 4.12 |
| Wedge | R | 5 | 3 | 25 | 3 | 4.57 / 16.00 / 32.70 | -6.62 / 4.39 / 5.00 | -3.31 / -0.27 / 7.63 | -3.26 / -0.18 / 4.19 | out -5.48 / -0.87 / 0.17 |
| Wedge | R | 7 | 1 | 19 | 15 | -1.60 / 5.87 / 18.91 | -0.66 / 0.01 / 2.56 | -8.14 / -2.98 / -0.01 | -2.52 / -0.01 / 2.20 | closes 0.01 / 2.98 / 8.14 |
| Sweep | R | give | 8 | 11 | 2 | 5.82 / 13.89 / 23.78 | 32.94 / 41.05 / 47.54 | -0.00 / 4.94 / 10.51 | -8.39 / -4.19 / -0.62 | strong 32.94 / 41.05 / 47.54 |
| Sweep | R | give | 9 | 11 | 4 | 8.52 / 13.36 / 25.00 | 0.81 / 16.10 / 23.18 | 0.04 / 4.01 / 9.44 | -11.68 / -9.80 / -1.65 | closes -9.44 / -4.01 / -0.04 |
| Sweep | R | E | 3 | 8 | 8 | 6.29 / 8.54 / 10.95 | 16.13 / 24.96 / 29.45 | -0.00 / 1.93 / 4.70 | -9.82 / -8.28 / -4.65 | closes -4.70 / -1.28 / 0.00 |
| Seam | R | D | 6 | 47 | 1 | -2.33 / 5.88 / 21.00 | 0.92 / 25.15 / 27.00 | -7.35 / -0.00 / 0.87 | -5.20 / 0.00 / 1.93 | trailD -21.49 / -7.00 / -4.05 |
| Seam | R | D | 7 | 47 | 5 | 4.41 / 7.52 / 17.91 | 7.60 / 32.20 / 34.00 | -5.19 / -0.00 / 10.32 | -2.35 / 0.00 / 4.47 | deep -5.19 / -0.00 / 10.32 |
| Seam | R | D | 8 | 47 | 19 | 3.98 / 6.00 / 10.67 | 5.63 / 41.84 / 42.28 | -6.80 / -0.00 / 1.75 | -6.78 / -0.10 / 0.85 | deep -6.80 / -0.00 / 1.75 |
| Seam | R | D | 11 | 47 | 15 | 4.33 / 7.95 / 21.00 | -40.49 / -38.46 / -23.73 | -5.77 / 0.13 / 5.77 | -3.64 / 0.34 / 6.37 | deep -5.77 / 0.13 / 5.77 |
| Seam | R | E | 6 | 21 | 1 | 5.30 / 6.36 / 21.00 | 24.14 / 26.57 / 27.00 | -2.47 / -0.00 / 3.95 | -1.89 / 0.00 / 1.93 | closes -3.95 / 0.00 / 2.47 |
| Mirror | R | H | 10 | 4 | 3 | 5.92 / 24.79 / 25.00 | -20.91 / -19.51 / -18.29 | -2.77 / -0.72 / -0.00 | -0.00 / 2.68 / 4.35 | insideH 0.10 / 2.30 / 4.96 |
| Mirror | R | B | 10 | 9 | 3 | 5.50 / 21.00 / 24.79 | -20.91 / -19.99 / -18.29 | -3.30 / -0.72 / -0.00 | -0.00 / 0.89 / 3.81 | insideH 0.10 / 1.43 / 4.96 |
| Sail | R | C | 6 | 5 | 3 | 5.50 / 8.10 / 21.00 | 1.04 / 26.97 / 29.00 | -4.71 / 0.00 / 0.00 | -0.64 / 0.00 / -0.00 | deep -4.71 / 0.00 / 0.00 |
| Sail | R | D | 6 | 4 | 3 | 6.12 / 8.30 / 21.00 | 19.92 / 29.00 / 29.01 | -4.71 / 0.00 / 1.18 | -0.64 / 0.00 / 0.12 | closes -1.18 / -0.00 / 4.71 |
| Glance | R | give | 9 | 75 | 4 | 2.97 / 8.95 / 20.39 | -11.65 / -5.00 / -2.51 | -7.64 / -1.09 / 5.82 | -7.67 / 0.00 / 1.67 | closes -5.82 / 1.09 / 7.64 |
| Glance | R | J | 11 | 17 | 4 | 5.50 / 6.87 / 20.50 | -37.03 / -36.85 / -19.95 | -2.53 / -0.00 / 2.07 | -1.86 / -0.00 / 1.03 | insideJ -0.02 / 0.15 / 17.05 |
| Scissors | R | D | 5 | 18 | 7 | -5.56 / 4.72 / 5.50 | -20.16 / -18.56 / 21.87 | -1.67 / -0.04 / 1.56 | -5.36 / -1.21 / 2.36 | followsDC -1.56 / 5.81 / 9.82 |
| Scissors | R | D | 6 | 18 | 13 | -4.06 / 0.18 / 6.00 | -12.18 / -6.36 / 23.00 | -5.13 / -0.13 / 3.08 | -7.61 / 0.00 / 4.13 | followsCD -10.05 / -7.17 / 2.93 |
| Scissors | R | F | 8 | 31 | 15 | 1.87 / 6.00 / 15.00 | 4.41 / 25.95 / 42.00 | -3.11 / 0.00 / 2.61 | -7.31 / -0.74 / 8.57 | followsEF -10.67 / 0.38 / 10.22 |
| Screen | R | F | 8 | 30 | 8 | -0.04 / 4.62 / 16.43 | 23.63 / 34.03 / 37.50 | -8.75 / -2.98 / 0.12 | -3.01 / -0.23 / 4.72 | deep -8.75 / -2.98 / 0.12 |
| Screen | R | 14 | 8 | 14 | 8 | -0.39 / 4.94 / 16.43 | 33.18 / 34.90 / 39.28 | -3.29 / -1.00 / 3.66 | -4.24 / -0.80 / 4.42 | closes -3.66 / 0.36 / 3.29 |
| Screen | F | S | 7 | 1 | 0 | 15.08 / 15.08 / 15.08 | 37.69 / 37.69 / 37.69 | 0.30 / 0.30 / 0.30 | 0.18 / 0.18 / 0.18 | closes -0.30 / -0.30 / -0.30, insideF -4.07 / -4.07 / -4.07 |
| Power | R | 18 | 4 | 35 | 5 | 0.86 / 16.25 / 21.00 | 8.99 / 12.00 / 13.83 | -5.98 / -0.59 / 0.00 | -3.82 / -0.00 / 0.44 | insideB -6.39 / -3.27 / 0.22 |
| Power | R | 20 | 6 | 39 | 9 | 0.23 / 8.48 / 30.00 | 4.78 / 26.70 / 27.07 | -8.20 / -1.65 / 0.87 | -3.37 / -0.00 / 1.41 | out -3.37 / -0.00 / 1.41 |
| Boot | R | give | 2 | 9 | 8 | 9.00 / 9.00 / 24.04 | -0.76 / 0.00 / -0.00 | -0.00 / -0.00 / 0.36 | -0.76 / 0.00 / -0.00 | towardStrong -0.76 / 0.00 / -0.00 |
| Boot | R | give | 3 | 9 | 2 | 5.90 / 6.00 / 21.00 | 5.36 / 5.99 / 6.00 | -1.00 / -0.00 / 1.51 | -2.01 / -0.14 / 0.00 | followsAR -1.70 / -1.42 / -0.50 |
| Boot | R | give | 9 | 9 | 2 | 5.53 / 6.00 / 21.00 | -6.49 / -6.00 / -6.00 | -1.06 / 0.00 / 1.21 | -1.15 / -0.00 / 1.60 | followsAR -4.53 / -4.22 / -3.22 |
| Boot | R | C | 4 | 8 | 3 | 5.91 / 6.01 / 21.00 | 13.54 / 13.99 / 14.00 | -0.21 / 0.00 / 1.37 | -0.51 / -0.11 / 0.00 | closes -1.37 / -0.00 / 0.21 |
| Boot | R | B | 4 | 7 | 3 | 5.41 / 5.99 / 6.01 | -1.94 / 13.99 / 14.00 | -0.89 / -0.00 / 0.00 | -0.27 / -0.12 / 0.00 | closes 0.00 / -0.00 / 0.89 |
| Channel | R | 19 | 5 | 3 | 1 | 5.90 / 5.99 / 20.39 | 4.89 / 10.87 / 10.92 | -1.10 / -0.90 / -0.14 | -1.27 / -0.74 / -0.10 | insideC -0.04 / 0.01 / 6.04 |
| Channel | R | 19 | 6 | 3 | 1 | 6.00 / 6.00 / 20.50 | 11.74 / 28.00 / 28.00 | -0.00 / -0.00 / 0.00 | -0.00 / -0.00 / 0.00 | out -0.00 / -0.00 / 0.00 |
| Channel | R | E | 6 | 1 | 1 | 6.00 / 6.00 / 6.00 | 28.00 / 28.00 / 28.00 | -0.00 / -0.00 / -0.00 | -0.00 / -0.00 / -0.00 | closes 0.00 / 0.00 / 0.00 |
| Relay | R | B | 4 | 3 | 1 | 5.55 / 5.98 / 5.98 | 7.43 / 7.86 / 11.87 | -2.76 / -0.17 / -0.15 | -1.31 / -1.25 / -0.87 | trailB -9.08 / -8.99 / -8.98 |

## Landmark arrival

At each decision take each last issued route or motion target, including the snapper outlet. A hit means that the body disk covered that target at a sampled physics step since it was issued. This measures target attainment, not completion of every leg of a route. Stems aimed through a break can change target before reaching their original aim. Block and seal jobs have no fixed landmark. The per-role column gives hits over assigned observations and median minimum distance.

| Card | N | Any hit | Slots |
|---|---|---|---|
| Mesh | 8 | 0 | A 0/8 (10.42), E 0/8 (59.67), F 0/8 (11.72), J 0/8 (59.69), S 0/8 (10.68) |
| Orbit | 28 | 12 | A 11/22 (0.29), E 0/28 (8.18), H 7/28 (4.43), J 9/28 (4.17), S 3/28 (5.09) |
| Stick | 23 | 14 | B 0/23 (6.06), C 4/23 (18.11), D 1/23 (9.18), E 0/23 (9.47), H 13/23 (0.18), J 12/23 (0.34), S 0/23 (6.90) |
| Dagger | 7 | 0 | B 0/7 (5.85), C 0/7 (46.91), D 0/7 (46.81), E 0/7 (0.88), H 0/7 (47.12), J 0/7 (46.85), S 0/7 (6.78) |
| Flood | 43 | 37 | C 6/43 (8.62), D 19/43 (1.93), E 21/43 (1.05), J 37/43 (0.04), R 18/36 (0.30), S 0/43 (7.71) |
| Return | 31 | 4 | B 0/31 (9.34), H 0/31 (9.19), J 1/31 (8.07), S 4/31 (4.49) |
| Switch | 6 | 4 | C 0/6 (13.73), D 3/6 (6.10), E 0/6 (31.92), H 0/6 (10.79), J 0/6 (19.50), S 1/6 (4.77) |
| Leak | 72 | 54 | C 38/72 (0.20), D 28/72 (3.70), H 0/72 (28.77), J 12/72 (13.87), S 10/72 (3.69) |
| Divide | 49 | 49 | D 25/49 (0.46), E 26/49 (0.14), F 32/49 (0.00), G 5/49 (2.96), H 24/49 (0.55), J 27/49 (0.08), S 9/49 (3.90) |
| Wheel | 18 | 8 | F 0/18 (11.51), G 0/18 (49.57), H 7/18 (2.86), J 0/18 (50.32), S 1/18 (4.28) |
| Wedge | 41 | 19 | E 16/41 (3.08), F 18/41 (1.97), G 10/22 (1.02), S 5/41 (5.88) |
| Sweep | 11 | 9 | C 0/11 (42.94), D 0/11 (42.61), E 0/11 (5.36), F 0/11 (4.27), J 9/11 (0.03), S 1/11 (5.21) |
| Seam | 47 | 40 | C 0/47 (41.33), D 0/47 (24.81), E 0/47 (44.27), F 40/47 (0.03), G 7/37 (2.89), H 0/47 (43.26), J 0/47 (41.02), S 3/47 (5.04) |
| Mirror | 9 | 0 | B 0/9 (7.71), C 0/9 (59.08), D 0/9 (6.98), E 0/9 (6.98), F 0/9 (5.74), H 0/9 (7.71), J 0/9 (59.73), S 0/9 (6.99) |
| Sail | 22 | 16 | C 11/22 (1.20), D 5/22 (8.66), E 9/22 (3.04), F 9/22 (2.82), J 16/22 (0.04), R 6/16 (2.07), S 0/22 (9.94) |
| Glance | 78 | 16 | B 0/78 (5.85), H 11/78 (8.70), J 0/78 (31.30), S 6/78 (4.53) |
| Scissors | 31 | 22 | C 13/31 (2.24), D 15/31 (0.70), E 10/31 (2.20), F 9/31 (3.48), H 0/31 (8.06), J 0/31 (11.19), S 3/31 (4.15) |
| Screen | 41 | 30 | C 0/41 (10.00), D 22/41 (0.14), E 26/41 (0.06), F 30/41 (0.03), H 21/41 (0.43), J 20/41 (0.96), R 1/5 (4.51), S 9/41 (1.98) |
| Power | 60 | 60 | D 60/60 (0.00), E 37/60 (0.09), F 41/60 (0.05), G 22/60 (4.04), H 38/60 (0.07), J 39/60 (0.05), S 10/60 (4.05) |
| Boot | 10 | 0 | A 0/10 (9.26), B 0/10 (6.68), C 0/10 (9.91), H 0/10 (7.03), J 0/10 (6.89), S 0/10 (6.96) |
| Channel | 3 | 0 | A 0/3 (6.40), B 0/3 (7.73), C 0/3 (6.30), D 0/3 (6.40), E 0/3 (8.60), F 0/3 (7.07), G 0/3 (5.97), H 0/3 (6.03), J 0/3 (0.91), S 0/3 (6.90) |
| Relay | 3 | 3 | A 3/3 (0.00), B 0/3 (6.71), C 0/3 (7.81), D 0/3 (18.38), E 0/3 (6.99), F 0/3 (9.87), J 1/3 (0.99), S 0/3 (6.89) |

Per-decision predicates and the truth join are in decisions.json.gz.
