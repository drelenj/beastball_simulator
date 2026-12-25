# CX-H15 lead review

Lead: Claude · 25 Dec 2026 · Codex `codex/cxh-15` @ 3d732cd15 · lead final `claude/cxh15-final` @ 75ef11d47. Status: IMPLEMENTED, TESTED. CTest 13/13. CI not run on the lead branch.

## Codex's results
CV1, 2,592 unused starts (CX_FRESH=9000000), H14 lead final to H15:

| | Mean gap m | Change | Goal side |
|---|---|---|---|
| Slant, out, dig, curl (1,728) | 5.45 to 5.30 | -.149 ± .045 | 1693, 1711 |
| Go, post (864) | 2.27 to 2.21 | -.061 ± .076 | 578, 606 |
| Curl alone (432) | 6.81 to 6.98 | +.177 ± .079 | 432, 432 |

Real, and small: 3% of the gap. The owner's pack held 3.21 m on short routes, but gave up the deep side.

"More plays ended in goals" is not established. Codex's own interval is +.082 (-.373 to +.538). On 288 other starts: value .97 to .96 (-.009 ± .450), goals 76 to 79, intended catches 153 to 139 (-.049 ± .064).

The sack defect is real and his correction is right.

## Why catches become goals: nobody goes
One second after a catch, H15 build, no defender had chosen to go to the carrier (Chase, Contain, Commit, Finish) on 58 of 122 plays. On those that ended in goals it was 35 of 65, and still 40 of 63 four seconds after the catch. 46 of 65 goals were scored with no grip contact on the carrier at all. I had been calling this missed tackles. It was mostly men who never went.

Two causes in `Search::defence`:
1. Covering any attacker without the ball earned a bonus, doubled for the man the call assigned him, after the pass had been caught. Going to the carrier earned none.
2. Each defender priced his own run as if every team-mate who could reach the carrier would stop him. So each left it to the others.

## Lead fix
After someone other than the snap receiver has the ball: the call is over, and covering a man counts only by how far finding him beats letting the carrier run. A team-mate counts as a stopper only by the existing belief that he is pursuing. No new constants.

Chosen on 72 starts at 94000000. Confirmed on 288 others (96000000 to 97100000), paired against Codex's build:

| | Codex | Lead final | Difference |
|---|---:|---:|---:|
| Nobody going, 1 s after a catch | 58 of 122 | 13 of 125 | |
| Goals after an intended catch | 64 of 127 | 55 of 131 | |
| Goals, 102 starts caught in both | 55 | 41 | -.137 ± .134 |
| Goals per start, all plays | .233 | .201 | -.031 ± .059 |
| Value per start | .59 | .41 | -.175 ± .396 |

The change in choice is clear. The drop in goals is likely, on the edge of the interval. The effect on whole plays is not established.

Regressions, same build pair: PL1 65 and 65 of 72, PL2 117 and 123 of 144, T2 322 and 322 of 360, TL1 161 and 161 of 336, TL2S 228 and 226 of 336, solo 400 of 400, standing 936 and 936 of 960. Jogging cards, 48 starts: caught 48 and 48, goals 43 and 46.

## Still open
- 36 of 56 goals after a catch are still scored with no grip contact. Men now go, arrive at speed and run past.
- The fix reads the pursuit belief only. A called claim ("I have him") does not raise it, though `uncovered` does use claims.
- A scrambling snap receiver still has the old pricing.
- Out-dig and the forecast misses are as Codex reports.
- Not rerun: the lead final on Windows, reversals, shoulder table.
