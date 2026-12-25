# Lead notes on the three locomotion packs · 25 Dec 2026

Supplied by DreLen: `defense`, `finishing`, `openfield`. Built on CX-H12 (3f448c4a5), before CX-H13. All 23 result files reproduce byte for byte; 25+27, 37 and 77 checks pass. `footwork.hpp` is the same file as in the footwork lab, and `defense` already carries the rating-sweep fix. Isolated labs; nothing here is in the engine. Each folder carries a frozen CX-H12 engine subset so it runs alone. Do not copy that subset into the engine.

## Defense against the CX-H13 defender
CV1, same 2,592 starts (CX_FRESH=3000000), ratings 0.5, 0.7, 0.9. Position when the window opens. `pack_cover.patch` applies to claude/cxh13-final (CX_PACK=1 with steps, 2 without). The pack's defender got exact, noiseless sightings with his own reaction delay; CX-H13's used what he remembers. The pack's inside-or-outside side was set by which side the drill is mirrored to.

| | CX-H13 | Pack, with steps | Pack, no steps |
|---|---:|---:|---:|
| Go and post, goal side of 864 | 556 | 0 | 0 |
| Go and post, mean gap m | 2.04 | 2.99 | 2.68 |
| Slant, out, dig, curl, goal side of 1,728 | 1,681 | 1,536 | 1,488 |
| Slant, out, dig, curl, mean gap m | 4.98 | 3.21 | 2.65 |
| All routes, mean gap by rating .5 / .7 / .9 | 4.10 / 4.08 / 3.82 | 3.67 / 3.00 / 2.74 | 3.35 / 2.49 / 2.15 |

CX-H13 protects deep and gives up the ground underneath, and rating hardly matters. The pack is closer underneath and rewards rating, but is behind on every deep route. Slant is the exception: the pack is no closer there.

## Finishing: the idea holds, the timings do not
Rating is fixed at 0.85 in the pack. At 0.7 every shot in every drill is refused by the motor; at 1.0 the wing play never gets its shot off. The cause is scripted flight times. With the shot over the raised block given longer to arrive, rating 0.7, 100 starts each:

| Shot flight, ms | Goals, jump | Goals, grounded |
|---|---:|---:|
| 510 (pack) | 0 | 0 |
| 600 | 36 | 0 |
| 700 | 54 | 0 |
| 800 | 65 | 0 |

In the engine players jump to catch and to contest, never to shoot or pass. The pack's Keeper only shades sideways: at 0.85 every ball caught and shot within 7 m scored.

## Open field: options hold up across ratings
Fresh mixed starts, 120, entries:

| Rating | Straight | Cut | Ahead | Behind | Pressure read | Any option |
|---|---:|---:|---:|---:|---:|---:|
| 0.7 | 0 | 85 | 31 | 0 | 86 | 94 |
| 0.85 (pack) | 0 | 79 | 43 | 41 | 91 | 100 |
| 1.0 | 0 | 90 | 53 | 39 | 100 | 108 |

At 0.7 the pass behind is refused every time, again because of a fixed flight time. The straight run is aimed at a defender in every start, so 0 is not a finding. Being within 0.95 m ends a run; no tackle is played. The reads see exact positions, and their thresholds were tuned on the same generator as the test starts. Use the comparison of options, not the rule.

In the engine, 16 PL3 banks of 24 with CX_PLAY_ON=1 (claude/cxh13-final build): 211 plays had a catch and at most 6 of those had a second throw.
