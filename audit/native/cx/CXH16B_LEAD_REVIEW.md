# CX-H16B lead review

Lead: Claude · 25 Dec 2026 · Codex `codex/cxh-16b` @ 6aae38759 · lead final `claude/cxh16b-final` @ 9d8bd7f1b. Status: IMPLEMENTED, TESTED. CTest 15/15 locally. CI not run on the lead branch.

The lab is what was asked for, and it found faults that free play had hidden. Codex's counts reproduce.

## 1. A ball on the turf was never tracked
Slow pickups with normal error, 3,552 tries: 2,229 (63%). Error sources removed one at a time: hand placement 2,468, sight 3,324, only the speed part of sight 3,089. One look misjudges speed by a few tenths of a metre a second, even for a ball at rest.

Players do join successive looks (`FlightRead`), but it returned early for any ball on the floor, so each look started again. The lab skipped the tracker altogether and used one raw look. Now a ball at turf height that is not rising or falling is tracked by the rolling law, and the lab uses the players' own tracker (`FlightRead::take`).

## 2. Nobody could catch at the waist
With no error at all, the whole 1.00 m row failed at every speed and side when standing. Upright, the palms reach that height only against the body. The bend was all or nothing. `Bend::needed` now gives the least bend that brings both palms to the ball clear of the chest, allowing for a ball to the side. Any catch on his feet uses it. No new constants.

At rating 0.7, no error, 5 and 15 m/s: standing or crossing, every height from .55 to 1.91 m at the middle column succeeds. Outer columns (0.72 m to the side) are the edge of reach.

## Results
| Lab | Codex | Lead final |
|---|---:|---:|
| Slow pickups, normal error, of 3,552 | 2,229 | 3,015 |
| Rolling at 4 and 6 m/s, normal error, of 4,032 | 1,270 | 2,761 |
| Upright catches, no error, of 1,440 | 219 | 293 |
| Off a bounce, given upright, no error, of 324 | 0 | 252 |
| Off a bounce, given a stoop, no error, of 324 | 284 | 270 |
| Dive pickups, no error, of 372 | 225 | 201 |
| Pickups by Catching .5 to 1.0, normal error, of 248 | 125, 131, 137, 139, 144, 150 | 179, 192, 198, 200, 207, 210 |

The first two rows mix two changes: a better tracker in the engine, and a fairer lab. Stoops off a bounce and dives fell a little; not chased.

Free play, 101000000, same starts:

| Drill | H16 lead | Codex | Lead final |
|---|---:|---:|---:|
| Standing, of 960 | 938 | 933 | 938 |
| PL1, of 72 | 65 | 64 | 66 |
| PL2, of 144 | 118 | 100 | 116 |
| Jogging cards, of 72 | 69 | 63 | 70 |
| TL1, of 336 | 137 | 138 | 139 |
| TL2S, of 336 | 207 | 209 | 205 |
| T2, of 360 | 329 | 328 | 328 |

Solo 400 of 400. Keeper saves 13,835 to 14,993 of 33,040, because he can now dip for low shots. Pinned in `h16b/lead`.

## Still open
- Pickups at a walk succeed 68%, against 95% at half speed. Hand edge first.
- Running away, a ball coming over the shoulder in line with the body hits his back.
- A dropping ball at turf height (5 m/s) fails everywhere: the half volley.
- Two rating reversals with no error, both Deceleration on balls rolling across at full run.
- Bend and rise times are Codex's assumptions, 0.40 and 0.50 s. No source found.

## Not rerun
Real cards, loose balls in PL3, CV1, Windows.
