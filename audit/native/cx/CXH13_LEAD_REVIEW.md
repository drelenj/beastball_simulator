# CX-H13 lead review

Lead: Claude · 25 Dec 2026 · Codex `codex/cxh-13` @ 115cb2aa6 · lead final `claude/cxh13-final` @ f2ed8e77c. Status: IMPLEMENTED, TESTED. Recommended for acceptance with the open items below. CTest 12/12 was run locally with the pace change in; only a seed offset in CV1 was added after. CI not run on the lead branch.

All PL3 runs: real cards, rusher on, CX_PLAY_ON=1, CX_COVER=1 unless stated. Intervals are 95%, paired by start.

## Cover works
192 starts, 70000000 to 70070000, Codex's build, arm c.

| Defence | Value per start | Plays with a catch* | Goals |
|---|---:|---:|---:|
| Old marking, no call | 2.52 | 109 | 98 |
| New marking, no call | 0.69 | 79 | 46 |
| New marking, call | 0.96 | 93 | 52 |

\* By any team-mate. New with call minus old: goals -0.240 ± 0.086 per start. Call minus no call: goals +0.031 ± 0.080, value +0.27 ± 0.57. The gain is the marking; the call adds nothing measurable. The gate that compared goals with and without the call could not see this, because both sides had the new marking.

CV1, 2,592 unused starts (CX_FRESH=3000000): the old marking, on Codex's own seeds, was never goal side on any route. New marking:

| Route | Goal side of 144 at 1 / 3 / 6 m | Median gap m at 1 / 3 / 6 m |
|---|---|---|
| Slant | 97 / 144 / 144 | 2.7 / 3.0 / 4.3 |
| Go | 30 / 86 / 144 | 1.1 / 1.0 / 1.9 |
| Out | 144 / 144 / 144 | 3.7 / 4.6 / 5.9 |
| Dig | 144 / 144 / 144 | 4.7 / 5.0 / 6.0 |
| Post | 56 / 97 / 143 | 2.6 / 2.0 / 2.5 |
| Curl | 144 / 144 / 144 | 5.3 / 6.0 / 6.9 |

He gives up the ground underneath, and a better-rated defender is no closer on slant, out, dig or curl.

## Fixed: deep balls thrown past the runner
After the window the timetable ran on at sprint pace (about 8.1 m/s). A man running with his hands ready holds about 0.9 of top. `schedule12` now carries on at that pace. Two other ideas failed first (going at the snap, alone and with this), so this was confirmed on starts not used to choose it.

| Starts | Catches | Value | Goals |
|---|---|---|---|
| 192 used to choose it | .474 to .510, +.036 ± .047 | +.411 ± .303 | +.057 ± .044 |
| 192 unused, 70080000 on | .500 to .552, +.052 ± .038 | +.094 ± .239 | +.010 ± .035 |

Unused starts, go ball: the runner's median shortfall at the aim point 6.5 to 2.6 m; post 2.7 to 1.7 m.

## Timed plays against plain routes, final build
192 starts: intended catches 98 (c) against 118 (a), -.104 ± .090; value -0.29 ± 0.60. By card, a then c: slant-go 30, 7; out-dig 38, 45; curl-post 25, 21; cross-over 25, 25. All of the loss is slant-go. In c he throws the go on 87 of 96 slant-go passes (16 banks), believes 51%, and 17% are caught.

Forecast, 376 throws: believed 52.6%, caught 54.3% overall, but wrong by band and card. Under 20% believed: 44 throws, 57% caught, nearly all posts. 40 to 60%: 104 throws, 52 against 41. Out-dig 70 against 94.

## After the catch
103 catches (final c, picked starts), 63 goals. Three or more defenders goal side at the catch in 83 of 103, and 48 of those scored. The nearest defender made at least one tackle try on 51 of 63 goals.

## Not rerun
Jogging cards, open 3v2, PL1, standing, PL2, tackling, solo, CPU, Codex's 960-start tables. No Keeper and four defenders, so goal counts are not a match forecast.
