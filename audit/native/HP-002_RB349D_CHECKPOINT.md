# OWNER BRIEFING

1. **Accomplished.** Built prior v2 from all 210 PC2 games. Added OPEN placement for both teams and two proposed offensive formations. Registered PC3 and ATLAS_EB2.
2. **What Native can do now.** Coaches can leave players where the rules allow them to stand, independently of their post-snap jobs. PC3 samples the expanded call list. EB2 uses the league results for the previous call list, including READ, CROSS and FLOOD.
3. **Unproven.** The sample covers one pairing. The PC2 data contain no measured OPEN, SPREAD or TRIPS choice effects. Those choices are restricted to PC3. No adjustments, new Archer strategy or cross-game memory were added.
4. **Blocking.** None in the requested gates.
5. **Recommended action.** Claude can check the recorded calls and dispatch PC3 for league measurement and EB2 for the separate prior comparison.

## RB-3.49d

DESIGN COMPLETE / IMPLEMENTED / TESTED for the cases below. Base `d554f727a7f6d1844c40dacf9caa78f14061eb08`. Implementation `25b883be50925f1a3ee3160afc7827645ed8d86e`. CPython 3.13.5. FINAL4_K10 remains the default. No league soak launched.

## Gates

| Gate | Result | Evidence |
|---|---|---|
| a | PASS | [Full suite](atlas49d/suite.txt), 1,096 tests and 23 subtests passed |
| b | PASS | [Six historical hash rows](atlas49d/legacy.txt) matched byte for byte. [FINAL2_K10](atlas49d/final2.txt) and [eight active references](atlas49d/preflight.txt) reproduced all pinned scores, traces, state hashes and config digests. |
| c | PASS | [56 focused tests](atlas49d/focused.txt), including OPEN reproduction on scrim and snap40 through the first play, both mirrors, legal pairs and prior verification |
| d | PASS | [PC3](atlas49d/one/games) seeds 1–4 and [EB2](atlas49d/eb/games) seeds 1–2 reached final with invariants passed |
| e | PASS | Four-lane [PC3](atlas49d/four/games) and [EB2](atlas49d/eb4/games) outputs matched the one-lane compressed records byte for byte on all six games |
| f | PASS | No clock, restart or event watchdog exception |

Seed-1 replays covered FINAL2_K10 46–92, FINAL3_K10 70–105, FINAL4_K10 68–141, PC 68–108, ATLAS 51–54, ATLAS_AR 69–87, PC2 57–86, ATLAS_EB 58–84 and ATLAS_EB_AR 86–73. FINAL3_K10_RH is the identical FINAL4_K10 switch tuple and pin. All earlier identity rows were preserved. Archived pins tied to earlier engines, including FINAL2_K10_CL on round 4 and FINAL2_K10_RB345, remain historical.

## Prior v2

[Run 49177506089](https://github.com/drelenj/beastball_simulator/actions/runs/49177506089), branch `soak-results/FINAL4_K10_PC2-49177506089`, commit `6451d3fa4952cc5faa014a3d0843de971ec334cd`. The 210 game IDs, seeds, pairings, PC2 configuration name and K10 workbook digest matched the schedule. All games finished with invariants passed. The [prior](atlas49d/prior-v2.json) covers 40,467 called snaps and 568 bucket × offence × defence cells. The pre-match loader verifies SHA-256. The prior revision is v2 and the file schema remains `atlas-league/3`.

`6d5e6af3946d2f80cc69b8192b9adb1fd84e6da6376b66313146bfe24fe39fb6`

| Side | Groups | Play variance | Group-mean variance | Mean sampling variance | τ² | N0 |
|---|---:|---:|---:|---:|---:|---:|
| Offence | 288 | 2.01981598 | 0.01891112 | 0.01508799 | 0.00382313 | 528.31532 |
| Defence | 104 | 2.01981598 | 0.01294385 | 0.00648767 | 0.00645618 | 312.85001 |

The builder retains 49b's EPVs, signed play rewards, distance pooling and joint-cell shrinkage. The 49c estimator subtracts the bucket × call mean, combines offence mirrors, and groups residuals by team and call with n ≥ 30. Subtract the mean within-group sampling variance from the sample variance of group means to estimate τ². N0 is play variance divided by τ². EB2 uses these unrounded side weights and the original scouting rule. Historical PC2 defensive pairs acquire the SET prefix at load. Every legal EB2 joint lookup has a cell.

Rebuild with `python3.13 -m audit.native.atlas.league_table GAMES prior-v2.json --source-run 49177506089 --eb`, where GAMES is the source run's games folder. Two builds matched byte for byte.

## Call domain and OPEN behaviour

- PC3 enables `play_calls`, `playbook2` and `playbook3` over FINAL4_K10. Each coach draws uniformly from legal tuples with an independent seeded stream. Offence uses (formation, play, N/M). Defence uses (alignment, scheme, ARCHER_DEFAULT). The record also contains formation and alignment fields, requested calls, effective calls, proposal flags, fallback reasons, and play outcomes.
- EB2 enables `play_calls`, `playbook2`, `atlas_adaptive`, `atlas_eb` and `atlas_eb2`. It calls BUNCH against SET. This preserves the source domain of the PC2 prior. The older configuration names retain their historical tuple shapes and pins.
- OPEN uses the same placement function as no calls, including the snapper, receiver, returning tackler, line constraints and corridor clearance. With both sides OPEN/FREE no Play is installed. The coach log and RNG state still exist. Whole-game configuration and state digests can therefore differ from a game without coaches.
- OPEN with jobs leaves placement untouched. MAN assignments use lateral ordering at the actual positions. Zone anchors use the existing minimum-travel assignment from those positions. Coaches receive the same public inputs as before. Athletes use PRISM menus. No extra forced live movement was added.

### Legal offensive pairs in PC3

| Formation | All snaps | Additional above 10 m | Additional at any regular scrimmage | Additional only at 10 m regular scrimmage |
|---|---|---|---|---|
| BUNCH | FREE, BLOCK, QUICK, CROSS, FLOOD, LANE_IS, LANE_OS, LANE_IW, LANE_OW | VERT | READ | JET |
| OPEN | Same nine | VERT | — | — |
| SPREAD | Same nine | VERT | READ | JET |
| TRIPS | Same nine | VERT | READ | JET |

Both mirrors are legal. The two motion plays need an authored approach lane 13 m from centre. OPEN guarantees no such lane. For the other plays, rank the nine non-snapper, non-receiver slots laterally from weak to strong, breaking ties by player ID. The first four form the weak group and the other five the strong group. Number each group inside out. FLOOD uses S3–S5. CROSS uses S1, W1, S5 and W4. Lane blockers bind by distance to the called lane, VERT uses each player's actual y, and BLOCK protects the carrier. QUICK uses the widest four slots, preferring slots within the existing quick-pass range on the new formations. READ and JET use S5 in BUNCH and S2 in both proposed sets.

Both SET and OPEN defence allow FREE and MAN everywhere, plus BASE_ZONE and ZONE_DROP above 20 m. A toss has no coach call. A personnel fallback in PC3 uses OPEN/FREE on both sides and records the requested calls and reason.

## Garvian Guardians vs Ala Apex

Garvian scores are first. Per-game counts combine both teams. Handoffs count completed exchanges. A fallback counts once per snap even when both coaches had to fall back.

| Arm | Seed | Score | Snaps | Fallback snaps | Planned / coordinated / opportunity | Play-clock turnovers |
|---|---:|---:|---:|---:|---:|---:|
| PC3 | 1 | 62–79 | 190 | 11 | 7 / 0 / 29 | 18 |
| PC3 | 2 | 99–108 | 205 | 0 | 8 / 2 / 25 | 10 |
| PC3 | 3 | 98–117 | 214 | 0 | 11 / 0 / 17 | 13 |
| PC3 | 4 | 72–96 | 191 | 0 | 5 / 0 / 20 | 20 |
| EB2 | 1 | 61–80 | 212 | 0 | 5 / 1 / 19 | 13 |
| EB2 | 2 | 24–70 | 212 | 0 | 2 / 1 / 12 | 20 |

### Calls and outcomes

The PC3 means divide totals by eight team-games. Standard errors use four observations, each the game total divided by two. Call shares pool effective calls over snaps. The PC3 requested and effective columns show totals with per-team-game means in parentheses. The PC3 SE applies to effective calls. EB2 uses the PC2 call domain and shows totals and pooled shares.

| Measure | PC3 requested | PC3 effective | PC3 SE | EB2 requested | EB2 effective | EB2 share |
|---|---:|---:|---:|---:|---:|---:|
| alignment · OPEN | 373 (46.625) | 380 (47.500) | 3.028 | 0 | 0 | 0.00% |
| alignment · SET | 427 (53.375) | 420 (52.500) | 3.129 | 424 | 424 | 100.00% |
| clock | — | 61 (7.625) | 1.143 | — | 33 | — |
| fallbacks | — | 11 (1.375) | 1.375 | — | 0 | — |
| formation · BUNCH | 198 (24.750) | 195 (24.375) | 1.477 | 424 | 424 | 100.00% |
| formation · OPEN | 177 (22.125) | 185 (23.125) | 2.240 | 0 | 0 | 0.00% |
| formation · SPREAD | 223 (27.875) | 221 (27.625) | 2.478 | 0 | 0 | 0.00% |
| formation · TRIPS | 202 (25.250) | 199 (24.875) | 2.868 | 0 | 0 | 0.00% |
| handoffs · coordinated | — | 2 (0.250) | 0.250 | — | 2 | — |
| handoffs · opportunity | — | 91 (11.375) | 1.329 | — | 31 | — |
| handoffs · planned | — | 31 (3.875) | 0.625 | — | 7 | — |
| play · BLOCK | 94 (11.750) | 91 (11.375) | 1.048 | 18 | 18 | 4.25% |
| play · CROSS | 67 (8.375) | 67 (8.375) | 0.966 | 48 | 48 | 11.32% |
| play · FLOOD | 74 (9.250) | 74 (9.250) | 0.829 | 35 | 35 | 8.25% |
| play · FREE | 62 (7.750) | 71 (8.875) | 1.560 | 81 | 81 | 19.10% |
| play · JET | 14 (1.750) | 13 (1.625) | 0.688 | 0 | 0 | 0.00% |
| play · LANE_IS | 85 (10.625) | 85 (10.625) | 0.774 | 48 | 48 | 11.32% |
| play · LANE_IW | 78 (9.750) | 76 (9.500) | 1.541 | 40 | 40 | 9.43% |
| play · LANE_OS | 75 (9.375) | 75 (9.375) | 0.688 | 90 | 90 | 21.23% |
| play · LANE_OW | 79 (9.875) | 77 (9.625) | 1.573 | 33 | 33 | 7.78% |
| play · QUICK | 67 (8.375) | 67 (8.375) | 1.048 | 9 | 9 | 2.12% |
| play · READ | 46 (5.750) | 46 (5.750) | 1.315 | 9 | 9 | 2.12% |
| play · VERT | 59 (7.375) | 58 (7.250) | 0.968 | 13 | 13 | 3.07% |
| scheme · BASE_ZONE | 149 (18.625) | 148 (18.500) | 1.061 | 1 | 1 | 0.24% |
| scheme · FREE | 252 (31.500) | 261 (32.625) | 1.344 | 276 | 276 | 65.09% |
| scheme · MAN | 255 (31.875) | 250 (31.250) | 1.561 | 147 | 147 | 34.67% |
| scheme · ZONE_DROP | 144 (18.000) | 141 (17.625) | 2.968 | 0 | 0 | 0.00% |

### Fallback reasons

- PC3 had 800 called snaps. Recorded 11 with `unavailable_slots`.
- EB2 had 424 called snaps. No fallbacks were recorded.

All 11 PC3 fallbacks occurred in seed 1. Eight were regular scrimmages and three were snap40. Both sides used OPEN/FREE. The slot check requires eleven available field players on each side and distinct, available snapper and receiver slots. The reason code does not distinguish which slot failed.

An offline pass through the league-table builder with the four PC3 records read all 800 snaps and retained all eight alignment × scheme combinations. This check used no new league data.

Run `python3.13 -m audit.native.atlas49d.sample` from the repository root to verify legal calls, both lane layouts, seed-1 pins, handoff totals, EB2 posterior means and the sampled choices, and regenerate [sample.json](atlas49d/sample.json).

## Garvian–Ala seed 1 identities

The two new configurations are registered in the [soak CLI](soak/run.py), [workflow](../../.github/workflows/soak.yml) and [K10 identities](soak/identities-k10.json).

**FINAL4_K10_ATLAS_EB2** 61–80

- trace_hash `2dd19244cf05230e61ac79f0a7ae1895c9838798bc145001460633c1779dd526`
- state_hash `40f81b3f352947be598a77a328bc0ff49cf0a0ad22f07d608aa1435ff5936b23`
- config_digest `d367d5ec59bc565e2114e8919daea7dda67731de73df8605ee928eb6bdbdac7d`

**FINAL4_K10_PC3** 62–79

- trace_hash `cd1f3f56c20d3fc6feea31e9c73789d6bacef4f73d147ae5f9b937b34818ac81`
- state_hash `860aeafea4c33f6154491da90ea871f2ae34c66b3cf4e25c8dd73a1c0b0e481b`
- config_digest `6f6562982e46db10769bae5b5cd4765345f5aa2056d39e439db8493d1639d434`

## Proposed formations

Both formations carry `codex_proposed` and use the existing snapper and receiver. All nine listed players line up 1 m behind the ball. Values are y in metres, written from the inside out on each side. Mirror M maps each y to 100 − y.

| Formation | Inspiration and target | Strong / weak y | Beastball rule or asset |
|---|---|---|---|
| SPREAD | Gridiron empty sets and Aussie-rules wide leads against FREE | 55, 63, 71, 80, 90 / 45, 36, 24, 10 | Uses 80 m of the 100 m width and retains the 13 m motion wing. The test runs VERT against FREE. |
| TRIPS | Gridiron trips with a backside isolation against MAN | 55, 63, 77, 80, 83 / 45, 42, 39, 13 | A close three-player group on the strong flank and an isolated weak receiver use the width outside the protected snap lane. The test runs CROSS against MAN. |

[Scene tests](../../native/rulebook/test_atlas49d.py) check both mirrors on scrimmage and snap40, the lane and neutral-zone checks, hold release, selected jobs, and separate READ and JET motion against OPEN/MAN.
