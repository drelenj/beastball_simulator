# Lead notes on the footwork lab · 25 Dec 2026

Supplied by DreLen as `Beastball-Footwork.zip`. The original reproduced byte for byte, 24 of 24 checks.

**One fix.** `trial()` was never given the sweep's `rating`, so its 216 pairs were 72 pairs three times over. `results/paired.csv` and `sweep.txt` here are from the corrected run. The README's sensitivity table is the old one.

| Corrected, both paths clear 0.60 m | Pairs | Extra gap at 1 s |
|---|---:|---:|
| Defender ignores the shoulders | 50 | 0.8 cm |
| 40% weight | 51 | 10.3 cm |
| 80% weight | 48 | 14.9 cm |
| Ratings 0.65 | 40 | 3.2 cm |
| Ratings 0.85 | 65 | 9.4 cm |
| Ratings 1.00 | 44 | 12.3 cm |

In 15 of 149 pairs the fake brought the two men more than 5 cm closer.

**What the engine lacks (claude/cxh12-final).** `menu.cpp` points the torso along the heading, so nobody can sell with his shoulders. `Motion`, what one player knows of another, has no torso, so nobody could read it.

**Cost of steps on routes.** Best time to within 0.5 m of the window, corner missed by at most 0.5 m, rating 0.7. Without steps / with steps: slant 2.06 / 2.01, out 2.05 / 2.27, dig 2.98 / 3.27, post 2.72 / 2.79, curl 2.78 / 2.82, long cross 2.97 / 3.23.
