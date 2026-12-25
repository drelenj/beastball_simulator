# CX-H14 lead review

Lead: Claude · 25 Dec 2026 · Codex `codex/cxh-14` @ 4bc94738c · lead final `claude/cxh14-final` @ a00dfcf25. Status: IMPLEMENTED, TESTED. Lead final recommended for acceptance; the shoulder fakes stay unproven. CTest 13/13. CI not run on the lead branch.

## Codex's result reproduces
Unused starts, base 90000000: standing 932 to 864 of 960, PL1 65 to 58 of 72, PL2 112 to 94 of 144.

## Why catching fell
Not the price of footwork. Two faults in how a request became a step (`footwork::steer`):

1. **Speed.** `follow` and the other servos ask for a small change with full drive for one millisecond. The step read full drive as top speed, or full brake as zero, and held it for 155 to 230 ms. `Command.pace` now carries the speed the servo asked for.
2. **Running steps at a shuffle.** A man moving his body 20 cm under a ball was committed to a foot as if running. Turning the parts of the step off one by one on the standing bank (932 without steps): hold no pace 888, hold no heading 873, no inside-foot limit 882, none of the three 932, every play identical to CX-H13. Below the walk-to-run speed (Froude 1/2, v² = g × leg / 2, 2.21 m/s from the existing hip and height standards) both feet share the ground, so steps now apply only above it.

Also: a man who stops pushing now coasts instead of finishing the acceleration of his step. Fault 1 alone recovered PL1 and PL2 but not the standing bank (871). Three smaller ideas of mine did not help the standing bank before the ablation found it.

## Lead final against CX-H13 and Codex's build
| Drill | CX-H13 | Codex | Lead final | Final minus H13, points |
|---|---:|---:|---:|---:|
| Standing, of 960 | 932 | 864 | 930 | -0.2 ± 0.3 |
| PL1, of 72 | 65 | 58 | 64 | -1.4 ± 6.1 |
| PL2, of 144 | 112 | 94 | 114 | +1.4 ± 6.7 |
| Jogging cards, of 96 | 92 | 78 | 94 | +2.1 ± 4.1 |
| TL1 tackles, of 672 (Codex 336) | 305 | 145 | 324 | +2.8 ± 4.9 |
| TL2S tackles, of 672 (Codex 336) | 447 | 202 | 437 | -1.5 ± 4.8 |
| T2 tackles, of 360 | 329 | 326 | 330 | +0.3 ± 3.8 |
| Solo goals, of 400 | 400 | 400 | 400 | 0 |

The fixes were chosen on the first three rows' starts. The other rows, and everything below, used other starts.

Real cards with the call and reads, 288 starts (91000000 to 91500000 and 92000000 to 92500000; Codex's build on the first 144):

| | CX-H13 | Lead final | Difference |
|---|---:|---:|---:|
| Intended catches per start | .507 | .569 | +.062 ± .063 |
| Goals per start | .267 | .309 | +.042 ± .068 |
| Value per start | 1.00 | 1.25 | +.26 ± .46 |

Against Codex's build, same 144 starts: catches +.139 ± .076. By card, H13 then final, of 72: slant-go 18, 41; out-dig 67, 57; curl-post 30, 34; cross-over 31, 32. **Out-dig is worse, -.139 ± .112.**

Forecast on slant-go: was 57% believed, 25% caught; now 59 and 58. Overall 56 and 60. Still out: out-dig 71 believed, 88 caught; under 20% believed, 25 throws, 64% caught.

Route timing with the passer holding: 144 of 144. cx_minute base, one pair of 4 s runs: 1.050 to 1.066 CPU s. Keeper table 13,670 saves of 33,040 (Codex 13,917, before footwork 13,653), pinned in `h14/lead`.

## Fakes do nothing yet
RL1, 576 pairs: used on 10, better on 0, worse on 4. Codex's build: used 92, +0.5 ± 1.4 cm. PL3, 288 starts, allowed minus not: catches -.042 ± .053, value -.04 ± .45.

A defender gives the shoulders at most 8.5% weight (6% at rating 0.7), against 80% in the owner's lab. The weight comes from every frame of training plays, including men who have turned to look for the ball. Shoulders at a plant were never measured on their own. Codex says so too.

## Cover
CV1, 2,592 unused starts: deep routes 2.04 to 2.27 m mean gap and 556 to 587 of 864 goal side; short routes 5.02 to 5.48 m. "Better defenders finish closer" was already true on deep routes in CX-H13. On short routes it is .16 m between ratings 0.5 and 0.9.

## Not rerun
PL3 routes only on the new build, open 3v2, Windows, Codex's step-time sensitivity.
