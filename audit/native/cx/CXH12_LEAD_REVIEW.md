# CX-H12 lead review

Lead: Claude · 25 Dec 2026 · Codex `codex/cxh-12` @ 3f448c4a5 (CI green, Linux and Windows) · drill logs added on `claude/cxh12-final` @ 6900b3f6b, no engine source changed (CI not run; local CTest 12/12, default output identical on one bank). Status: IMPLEMENTED, TESTED. **Not recommended for acceptance yet.**

## Whistle to whistle, 240 starts, 50000000 to 50090000

The CX-H12 value gate was mine and unfair: a catch ended the play, a run went on. `CX_PLAY_ON=1` follows both.

| Engine and arm | Intended catches | Throws | Goals | Value per start |
|---|---:|---:|---:|---:|
| H11 a (5cc887062) | 177 | 230 | 134 | +2.82 |
| H11 c | 175 | 220 | 153 | +3.30 |
| H12 a | 130 | 200 | 117 | +2.13 |
| H12 c | 177 | 226 | 154 | +3.37 |

Paired value: H12 a to c +1.24 ± 0.56; H11 a to H12 a −0.70 ± 0.44; H11 a to H12 c +0.54 ± 0.55; H11 c to H12 c +0.07 ± 0.60. Paired catches, H11 a to H12 c: 0.0 ± 7.1 points per start.

## Defence
96 starts of H12 c. Deep man moving toward the line at the throw in 91 of 98 throws, median 5.4 m/s. On slant-go, no defender goal side at the catch in 22 of 22. `defence.cpp` marks the man's place one cadence ahead, at most an arm's length goal side.

## Cuts
Searched entry speed and turning point with `cx::move` and rating 0.7 limits. Quickest time to within 0.5 m of the window, passing within 0.5 m of the corner, against the timetable's earliest: slant 2.06 / 3.22, out 2.05 / 3.11, dig 2.98 / 4.03, post 2.72 / 4.04, curl 2.78 / 3.60, long cross 2.97 / 4.23, short cross 2.04 / 3.24.

## Not rerun
Jogging cards, open 3v2, PL1, standing, PL2, tackling, solo, CPU. No Keeper and only four defenders in this drill, so goal counts are not a match forecast.
