# OWNER BRIEFING

1. **Accomplished.** Added the planned READ exchange, two proposed passing plays and a coach policy that uses league results to set the weight of prior evidence.
2. **What Native can do now.** The receiver can read a defender as he secures the snap and choose a give or keep. The coach can use different prior weights on offence and defence while scouting this game's opponent.
3. **Unproven.** The local samples cover Garvian Guardians and Ala Apex only. They do not establish league effects. The adaptive policies use the 49b playbook until there is a prior for the new calls.
4. **Blocking.** None in the requested gates.
5. **Recommended action.** Claude can check the saved records and use PC2 for the enlarged table soak. The two EB configurations are separate measurements on the existing table.

## RB-3.49c

DESIGN COMPLETE / IMPLEMENTED / TESTED for the requested cases. Based on `3695f41f9ff66d51715d59e80676b720c3dfc9ae`. Implementation `8e665e8a879b43e07ab7760d8121f780c77fe1eb`. CPython 3.13.5. No league soak launched.

## Gates

| Gate | Evidence | Result |
|---|---|---|
| a | [Full suite](atlas49c/suite.txt) | 1,072 passed, 23 subtests passed |
| b | [Legacy rows](atlas49c/legacy.txt), [preflights](atlas49c/preflight.txt) | Six rows byte-identical. FINAL3_K10 70–105, FINAL4_K10 68–141, PC 68–108, ATLAS 51–54 and ATLAS_AR 69–87 matched their pinned identities. |
| c | [Focused tests](atlas49c/focused.txt) | 32 passed including synthetic variance and N0, EB split, both conflict assignments, mirrored READ, CROSS and FLOOD scenes |
| d | [PC2](atlas49c/one/games), [EB](atlas49c/eb/games), [EB_AR](atlas49c/ar/games) | Four PC2 games (759 snaps), two EB games and the alternating arm's seed 1 finished with invariants passed |
| e | [Four lanes](atlas49c/four/games) | All four compressed PC2 files matched one lane byte for byte |
| f | Watchdogs | All executions completed without a stall or watchdog exception |

## League weights

Source [run 49143517283](https://github.com/drelenj/beastball_simulator/actions/runs/49143517283), commit `b7e9349731c8d00d9741baff357dc4b25fab1696`. All 210 games, 40,846 snaps. The [builder](atlas/league_table.py) reproduces the 49b EPVs, marginal rewards and all 416 joint rows exactly. The [atlas-league/3 table](atlas49c/prior.json) adds EB inputs. Its pinned SHA-256 is `f956010de1096aa7ef244535074159cb6ce259865290e9ca3b1bc3faa22c336d`.

| Side | Groups | Play variance | Variance of group means | Mean sampling variance | tau² | N0 |
|---|---:|---:|---:|---:|---:|---:|
| Offence | 228 | 2.01815268 | 0.01532620 | 0.01423075 | 0.00109545 | 1842.29847 |
| Defence | 104 | 2.01815268 | 0.00957994 | 0.00648686 | 0.00309308 | 652.47280 |

The estimates differ from the lead's approximate 700 and 440. I used the existing 49b play reward, net points plus signed next-snap EPV in the period less current EPV. The variance across those rewards is 2.01815, compared with the preliminary 2.48. Each observation is centred on its bucket and call mean. Offence combines mirrors into formation and play. Defence uses scheme and Archer plan and the defending team's identity. Eligible team × call groups have at least 30 observations. Each group contributes equally. Its estimated sampling variance is the sample variance of its centred observations divided by its count. Subtract their mean from the sample variance of group means and floor at zero. Divide raw play variance by this estimate of tau². A zero estimate means full pooling. There is no cap or rounding in use.

For a cell with prior mean m, observation variance v and n results, the posterior mean is (N0 × m + sum of rewards) / (N0 + n) and variance v / (N0 + n). The coach uses the weight for the side currently choosing. Counts, scouting, public inputs, mirror draw and per-team RNG are unchanged. EB_AR uses EB on A for odd seeds, B for even seeds. Its opponent uses the 49b adaptive policy with N0 = 5. PC2 alone enables `playbook2` with random calls. FINAL4_K10 remains the default.

## Planned READ

READ draws on the gridiron read option. It is available at every regular scrimmage, including the attacking 10 m, and excluded on snap40. In BUNCH the widest strong-side runner stages 2.5 m behind the receiver at his original y. He aims diagonally to 2.5 m beyond the receiver and 3 m across centre. The other attackers protect the receiver using BLOCK jobs. The play itself supplies the run call and mesh to the two participants. It uses JET's physical snap flight calculation, 0.12 s hand clearance allowance and lane check.

The snap forecast is recorded at release. The scheduled decision is conditional on actual control, at the first engine decision instant on the secure interrupt. It does not assume a catch at the forecast millisecond. The receiver uses his own perceived tracks and RB-3.48 eligibility, conflict defender and carry values. Playmaking chooses give or keep through the carrier Menu. If the designated exchange is unavailable, the receiver goes to the ordinary menu and the planned decision is recorded as other. A keep continues BLOCK protection. A give uses the RB-3.48 exchange delay and is tagged planned. The per-call `read` record keeps mesh, meet, decision and handoff separate, including receiver speed in m/s at a completed handoff. Private read evidence is excluded from coach history.

In the mirrored R-50 MAN tests the runner had 12.160 m/s speed, 3.790 m/s forward and relative speed 0.340 of his top speed at the secure interrupt. The perfect-Playmaking tests using the same perceived tracks as the RB-3.48 conflict scenes returned give when the defender took the carrier and keep when he took the runner.

## Garvian Guardians vs Ala Apex

PC2 scores are Garvian first. Counts below are match totals for both teams. Planned completions include JET and READ. The READ column for completions counts READ only.

| Seed | Score | Snaps | Fallback snaps | Mesh / secure / scheduled decisions | Give / keep / other | READ completions | Planned / coordinated / opportunity completions | Clock turnovers |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 57–86 | 175 | 9 | 14 / 14 / 14 | 6 / 5 / 3 | 6 | 10 / 1 / 28 | 17 |
| 2 | 51–91 | 193 | 0 | 15 / 15 / 15 | 6 / 5 / 4 | 6 | 7 / 2 / 22 | 18 |
| 3 | 59–95 | 204 | 0 | 14 / 14 / 14 | 5 / 5 / 4 | 5 | 8 / 2 / 23 | 14 |
| 4 | 77–74 | 187 | 11 | 9 / 9 / 9 | 7 / 1 / 1 | 7 | 11 / 1 / 24 | 14 |

READ logged 52 decisions at the scheduled millisecond. Other outcomes by reported eligibility failure were `forward` 7, `passing_speed` 5. Catch speeds across 24 READ completions ranged from 9.94 to 12.31 m/s with a median of 11.23 m/s.

Effective calls include FREE fallbacks. Mirrors are combined. Means divide totals by eight team-games. SE uses the four independent game totals divided by two per team.

| Call or event | Total | Per team-game | SE |
|---|---:|---:|---:|
| FREE | 88 | 11.000 | 0.540 |
| VERT | 59 | 7.375 | 0.851 |
| BLOCK | 69 | 8.625 | 0.427 |
| LANE_IS | 77 | 9.625 | 0.718 |
| LANE_OS | 61 | 7.625 | 0.427 |
| LANE_IW | 68 | 8.500 | 0.677 |
| LANE_OW | 68 | 8.500 | 0.289 |
| QUICK | 68 | 8.500 | 1.291 |
| READ | 52 | 6.500 | 0.677 |
| FLOOD | 70 | 8.750 | 1.315 |
| CROSS | 65 | 8.125 | 1.087 |
| JET | 14 | 1.750 | 0.250 |
| def_FREE | 250 | 31.250 | 1.392 |
| def_MAN | 247 | 30.875 | 1.712 |
| def_BASE_ZONE | 120 | 15.000 | 1.541 |
| def_ZONE_DROP | 142 | 17.750 | 1.831 |
| mesh | 52 | 6.500 | 0.677 |
| read_decision | 52 | 6.500 | 0.677 |
| give | 24 | 3.000 | 0.204 |
| keep | 16 | 2.000 | 0.500 |
| other | 12 | 1.500 | 0.354 |
| READ starts | 24 | 3.000 | 0.204 |
| READ completions | 24 | 3.000 | 0.204 |
| handoffs_planned | 36 | 4.500 | 0.456 |
| handoffs_coordinated | 6 | 0.750 | 0.144 |
| handoffs_opportunity | 97 | 12.125 | 0.657 |
| clock | 63 | 7.875 | 0.515 |

Fallbacks by request and reason, counted separately for the two coaches.

| Request / reason | Count |
|---|---:|
| BASE_ZONE/ARCHER_DEFAULT/unavailable_slots | 4 |
| BUNCH/BLOCK/N/unavailable_slots | 1 |
| BUNCH/CROSS/M/unavailable_slots | 1 |
| BUNCH/CROSS/N/unavailable_slots | 2 |
| BUNCH/FLOOD/M/unavailable_slots | 1 |
| BUNCH/FREE/M/unavailable_slots | 1 |
| BUNCH/FREE/N/unavailable_slots | 1 |
| BUNCH/LANE_IS/M/unavailable_slots | 1 |
| BUNCH/LANE_IS/N/unavailable_slots | 1 |
| BUNCH/LANE_OS/M/unavailable_slots | 1 |
| BUNCH/LANE_OS/N/unavailable_slots | 1 |
| BUNCH/LANE_OW/M/unavailable_slots | 1 |
| BUNCH/QUICK/M/unavailable_slots | 3 |
| BUNCH/READ/M/unavailable_slots | 1 |
| BUNCH/READ/N/unavailable_slots | 1 |
| BUNCH/VERT/M/unavailable_slots | 3 |
| FREE/ARCHER_DEFAULT/unavailable_slots | 5 |
| MAN/ARCHER_DEFAULT/unavailable_slots | 8 |
| ZONE_DROP/ARCHER_DEFAULT/unavailable_slots | 3 |

### Both coaches on EB

The comparator is the highest prior mean against a uniform legal mix, before scouting or sampling. Offence ignores mirror.

| Seed | Score | Offence differed | Defence differed | Both sides combined |
|---|---:|---:|---:|---:|
| 1 | 58–84 | 129/212 (60.85%) | 55/212 (25.94%) | 184/424 (43.40%) |
| 2 | 58–85 | 109/199 (54.77%) | 41/199 (20.60%) | 150/398 (37.69%) |
| Pooled | — | 238/411 (57.91%) | 96/411 (23.36%) | 334/822 (40.63%) |

Run `python3.13 -m audit.native.atlas49c.sample` from the repository root to verify the pins, EB posterior means and sampled maxima, handoff and decision links, one/four lane file equality and regenerate [sample.json](atlas49c/sample.json). To rebuild the prior use `python3.13 -m audit.native.atlas.league_table GAMES prior.json --source-run 49143517283 --eb`.

## Pinned Garvian–Ala seed 1 references

[Soak identities](soak/identities-k10.json) are pinned for the K10 workbook.

**FINAL4_K10_PC2** 57–86

- trace_hash `ebf32e27357a4ede183063e0a5f852a262ccdd9eb6b66744d468cdaff8ccd5c1`
- state_hash `10951284493a978cdaa6c38bf887e9b2cb641a9334111a2ebb7a44b375803b3a`
- config_digest `ca4d510ee6c24122cfb849bab6600e67c786f00999ee24ba2036695a3213ae89`

**FINAL4_K10_ATLAS_EB** 58–84

- trace_hash `6f9714ad77a3cf41a158e0881b83e2ecc1a2fa129736ffe05be8ac11a0210ee6`
- state_hash `48922caab1b5d0e7738520a5705da32d3c6e31d8040d5a3e4137da5b86fee3a0`
- config_digest `10a164b47bda3d64ce07cb7b1e646bf0b132aa7ef78588c7c7befb498dcae418`

**FINAL4_K10_ATLAS_EB_AR** 86–73

- trace_hash `3955780ad06fdcd1e4d8f8f73badf0cc4a480ad01608ebc4ae8fdb20b69fa781`
- state_hash `27b6e5e00b396e6287e8a68b00ab21db277b13ab9a46fa928f7c6c067e05e556`
- config_digest `2e8998275ce17959ea43c2a389b38a7157bfe6b7c33fdf7e6e5b3ec4035d85b2`

## Proposed entries

Both entries carry `codex_proposed` in the [playbook](../../native/rulebook/playbook.py). They use existing QUICK route and early-read menus, with BLOCK protection by the remaining eligible attackers. Receiver routes are mirrored with the formation. Depth is measured from scrimmage and clipped 2 m inside the end line.

| Entry | Inspiration and target | Assignments and Beastball asset |
|---|---|---|
| FLOOD | Gridiron three-level flood against ball-relative FREE help | Three strong-side routes at depths 12, 7 and 2 m finish 18, 23 and 28 m wide. Uses the 100 m field width to offer three depths on the same side. |
| CROSS | Gridiron mesh and basketball crossing cuts against MAN | Inner receivers cross at depths 3 and 6 m to opposite 8 m offsets. Two wide runners clear to 17 m offsets at depth 12 m. Uses the lateral space on both sides of the protected snap lane. |

[Scene tests](../../native/rulebook/test_atlas49c.py) exercise both mirrors for each proposal against its target defence, check the route choices and check for snap violations.
