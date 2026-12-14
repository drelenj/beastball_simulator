# OWNER BRIEFING

1. **Accomplished.** Built the third league prior from 210 PC3 games and added the seven requested Field Manual cards to PC4. Added the approved Switch shout to the primitive registry.
2. **What Native can do now.** EB3 learns formation and defensive alignment along with play and scheme. PC4 draws from the enlarged legal call set. The zone observer measures first-row breaks, coverage at catches, progress after contact and continued anchor assignments.
3. **Unproven.** This is one pairing. The prior predates the manual calls. The six sample games do not measure league strength, typical coaching variance or card effectiveness. The practice scenes exercise specific situations. They do not reproduce every film sequence on the cards.
4. **Blocking.** None for the requested gates.
5. **Recommended action.** Claude can review the recorded calls, the Switch primitive and the card adaptations before dispatching PC4 and EB3 separately.

## RB-3.49e

Base `c8f07c8b3b535031d7428589de918f7994488cf3`. Branch `codex/rb-3-49e`. CPython 3.13.5. FINAL4_K10 remains the default. No league soak launched. No new coach rating model, playbook proposals, audibles, Archer plans or later manual chapters in this block.

DESIGN COMPLETE / IMPLEMENTED / TESTED for the listed cases. Implementation commit `54034e86e7a98dcad92a9a189e82aaafd68a1e4a`.

## Gates

| Gate | Status | Evidence |
|---|---|---|
| a | PASS | [1,117 tests and 23 subtests](atlas49e/suite.txt) |
| b | PASS | [Six historical rows](atlas49e/legacy.txt) identical. [Ten K10 preflights](atlas49e/preflight.txt) matched score, trace, state and digest. Four PC3 zone replays matched score, trace, state and call records. Existing pins unchanged. |
| c | PASS | [21 focused tests](atlas49e/focused.txt). Both mirrors, neutral zone, lane and hold, D4 delay and abort, legal combinations, prior checksum, source and complete lookup coverage. |
| d | PASS | Four [PC4](atlas49e/one/games) and two [EB3](atlas49e/eb/games) games reached final, all invariants passed. |
| e | PASS | Same six compressed game records byte-identical with [four PC4 lanes](atlas49e/four/games) and [four EB3 lanes](atlas49e/eb4/games). |
| f | PASS | No game hung or triggered the watchdog. |

Preflights covered FINAL2_K10, FINAL3_K10, FINAL4_K10, PC, ATLAS, ATLAS_AR, PC2, ATLAS_EB, ATLAS_EB_AR and ATLAS_EB2. FINAL3_K10_RH uses the FINAL4_K10 switches and identity. Archived identities tied to earlier engines were preserved without replay. Initial suite checks caught the missing primitive inventory documentation and an incomplete list in the config enumeration test. Both are updated in the passing suite.

## Prior v3

The source is [PC3 run 49206048137](https://github.com/drelenj/beastball_simulator/actions/runs/49206048137), branch `soak-results/FINAL4_K10_PC3-49206048137`, commit `66fc5617b32c0fc594fcea6bea415ada12979c48`. All 210 scheduled game IDs were present, final and invariant-clean. The [committed prior](atlas49e/prior-v3.json) contains 39,511 snaps and 4,436 joint cells, including pooled cells. The loader checks SHA-256 `051b436d4f0d4cca41cf62654a481c92b6bf1fabb953d8cb46e26cce58e8d095` before play.

| Side | Groups n ≥ 30 | Play variance | Group variance | Sampling variance | τ² | N0 |
|---|---:|---:|---:|---:|---:|---:|
| Offence | 760 | 2.31159974 | 0.06113726 | 0.05958356 | 0.00155370 | 1487.80463 |
| Defence | 208 | 2.31159974 | 0.01722339 | 0.01386891 | 0.00335447 | 689.10942 |

The RB-3.49c estimator pools offensive mirrors and retains the entire defence tuple. Subtract bucket × call means, calculate the variance of team × call means and subtract average within-group sampling variance. Divide play variance by that difference to get N0. The existing five-observation pooling rule applies first to distance-band marginals and then to joint rewards. Both EB3 coaches use the unrounded estimates, public in-game scouting and seeded Thompson draws at 100. EB3 uses the PC3 menu. PC4 uses independent uniform draws over legal tuples.

Rebuild with `python3.13 -m audit.native.atlas.league_table GAMES prior-v3.json --source-run 49206048137 --eb` from the source games directory supplied as GAMES.

## Samples and zone diagnosis

All games are Garvian Guardians (A) vs Ala Apex (B). Scores list A first. PC4 means divide totals by eight team-games. SE uses four independent seed totals divided by two. EB3 shares pool effective snaps. Manual outcomes combine mirrors and report net points on the play from the snapping team's perspective, with descriptive play-level SE. End categories use the engine's recorded reason. Take counts are shouts, deliveries and pair swaps. Two deliveries are required for one swap.

All 89 take shouts arrived at 200 ms. Each of the 23 changes of assignment followed delivery from both markers. No fallback was recorded.

| Arm | Seed | A–B | Snaps | Fallback snaps | Sent / delivered / executed |
| --- | --- | --- | --- | --- | --- |
| FINAL4_K10_PC4 | 1 | 42–134 | 181 | 0 | 20 / 20 / 5 |
| FINAL4_K10_PC4 | 2 | 87–136 | 199 | 0 | 14 / 14 / 4 |
| FINAL4_K10_PC4 | 3 | 105–137 | 205 | 0 | 30 / 30 / 7 |
| FINAL4_K10_PC4 | 4 | 77–95 | 189 | 0 | 25 / 25 / 7 |
| FINAL4_K10_ATLAS_EB3 | 1 | 50–122 | 230 | 0 | 0 / 0 / 0 |
| FINAL4_K10_ATLAS_EB3 | 2 | 71–81 | 216 | 0 | 0 / 0 / 0 |

| Group | Selection | PC4 count | PC4 per team-game ± SE | EB3 count | EB3 share |
| --- | --- | --- | --- | --- | --- |
| alignment | OPEN | 282 | 35.250 ± 1.984 | 135 | 30.27% |
| alignment | SET | 492 | 61.500 ± 3.221 | 311 | 69.73% |
| formation | BUNCH | 210 | 26.250 ± 0.968 | 30 | 6.73% |
| formation | OPEN | 172 | 21.500 ± 0.540 | 147 | 32.96% |
| formation | SPREAD | 200 | 25.000 ± 2.407 | 107 | 23.99% |
| formation | TRIPS | 192 | 24.000 ± 1.768 | 162 | 36.32% |
| play | 45 Bunch Levels Return | 4 | 0.500 ± 0.354 | 0 | 0.00% |
| play | 45 Bunch Stretch Counter | 1 | 0.125 ± 0.125 | 0 | 0.00% |
| play | 54 Bunch Levels Return | 7 | 0.875 ± 0.239 | 0 | 0.00% |
| play | 54 Bunch Stretch Counter | 11 | 1.375 ± 0.515 | 0 | 0.00% |
| play | BLOCK | 84 | 10.500 ± 0.935 | 101 | 22.65% |
| play | CROSS | 80 | 10.000 ± 0.866 | 77 | 17.26% |
| play | FLOOD | 66 | 8.250 ± 0.854 | 60 | 13.45% |
| play | FREE | 68 | 8.500 ± 0.540 | 44 | 9.87% |
| play | JET | 6 | 0.750 ± 0.144 | 0 | 0.00% |
| play | LANE_IS | 74 | 9.250 ± 1.315 | 9 | 2.02% |
| play | LANE_IW | 68 | 8.500 ± 1.683 | 55 | 12.33% |
| play | LANE_OS | 73 | 9.125 ± 0.625 | 6 | 1.35% |
| play | LANE_OW | 64 | 8.000 ± 2.151 | 9 | 2.02% |
| play | QUICK | 64 | 8.000 ± 1.080 | 29 | 6.50% |
| play | READ | 41 | 5.125 ± 1.248 | 21 | 4.71% |
| play | VERT | 63 | 7.875 ± 0.851 | 35 | 7.85% |
| scheme | 10-1-0 Set Cloud | 47 | 5.875 ± 0.515 | 0 | 0.00% |
| scheme | 10-1-0 Set Exchange | 43 | 5.375 ± 0.747 | 0 | 0.00% |
| scheme | 10-1-0 Set Grid | 46 | 5.750 ± 0.661 | 0 | 0.00% |
| scheme | 10-1-0 Set Robber | 47 | 5.875 ± 0.625 | 0 | 0.00% |
| scheme | 10-1-0 Set Switch | 54 | 6.750 ± 1.250 | 0 | 0.00% |
| scheme | BASE_ZONE | 51 | 6.375 ± 0.315 | 4 | 0.90% |
| scheme | FREE | 177 | 22.125 ± 1.360 | 337 | 75.56% |
| scheme | MAN | 206 | 25.750 ± 0.924 | 104 | 23.32% |
| scheme | ZONE_DROP | 103 | 12.875 ± 1.819 | 1 | 0.22% |
| take | executed | 23 | 2.875 ± 0.375 | 0 | — |
| take | received | 89 | 11.125 ± 1.712 | 0 | — |
| take | sent | 89 | 11.125 ± 1.712 | 0 | — |

| Card | n | Offence net points per play ± SE | Ends |
| --- | --- | --- | --- |
| D2 | 46 | 0.565 ± 0.215 | boundary × 1, clock × 2, period_end × 2, score × 7, tackle × 6, turnover/boundary × 13, turnover/fumble × 3, turnover/interception × 5, turnover/shot_recovery × 5, turnover/strip × 1, turnover/zone_residence × 1 |
| D4 | 54 | 0.185 ± 0.220 | boundary × 3, clock × 2, period_end × 2, score × 5, tackle × 20, turnover/boundary × 11, turnover/fumble × 3, turnover/interception × 3, turnover/shot_recovery × 4, turnover/strip × 1 |
| D5 | 47 | 0.574 ± 0.263 | boundary × 3, clock × 6, foul/ZR-C × 1, period_end × 2, score × 8, tackle × 10, turnover/boundary × 7, turnover/fumble × 1, turnover/interception × 3, turnover/shot_recovery × 6 |
| D6 | 43 | 0.628 ± 0.221 | boundary × 3, clock × 2, foul/ZR-C × 1, score × 6, tackle × 13, turnover/boundary × 4, turnover/fumble × 3, turnover/interception × 5, turnover/nth_tackle × 3, turnover/shot_recovery × 2, turnover/strip × 1 |
| D7 | 47 | 0.255 ± 0.144 | boundary × 1, clock × 2, foul/ZR-1 × 1, period_end × 2, score × 3, tackle × 16, turnover/boundary × 9, turnover/fumble × 4, turnover/interception × 2, turnover/nth_tackle × 4, turnover/shot_recovery × 1, turnover/strip × 2 |
| S10 | 12 | 0.417 ± 0.543 | boundary × 1, clock × 1, score × 2, tackle × 2, turnover/fumble × 1, turnover/nth_tackle × 2, turnover/shot_recovery × 2, turnover/strip × 1 |
| S9 | 11 | 0.000 ± 0.000 | clock × 1, foul/ZR-1 × 1, tackle × 7, turnover/boundary × 1, turnover/strip × 1 |

| Scheme | n | Past row | Of which catches | Seconds | Metres | Unclaimed / plays | Unclaimed / catch plays | Contacts | Yards after contact | Crossed line | Anchor seconds | Time share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BASE_ZONE | 148 | 104 | 10 | 3.646 ± 0.119 | 18.905 ± 0.978 | 5/148 (3.4%) | 5/8 | 46 | 5.865 ± 2.529 | 122 | 4.722 ± 0.389 | 73.7% |
| ZONE_DROP | 141 | 97 | 6 | 3.886 ± 0.124 | 19.995 ± 1.013 | 11/141 (7.8%) | 11/17 | 44 | 10.447 ± 2.720 | 122 | 3.551 ± 0.319 | 70.8% |

### How to read the zone table

The four Garvian–Ala PC3 replays use seeds 1–4. The [observer](atlas49e/zones.py) checks score, trace hash, state hash and the complete serialized call list against the committed RB-3.49d games. It samples at engine steps and stops at opposing control. Both alignments are pooled. The table reports mean ± SE over qualifying plays.

- First row uses the shallowest assigned anchor depth. Time starts at restart release. Distance is signed downfield metres from the line at first attacking control beyond that row, including a runner crossing under control. A reception requires a pass release followed by allied control. The crossing table includes controlled recoveries. Step resolution limits the timing.
- In-zone catches are within 10 m of any anchor. An unclaimed receiver has no defending field player's latest intent targeting him at the catch. This is an assignment measure. The records also give nearest defender distance. The denominators are all snapped zone plays and only plays with an in-zone catch. One play counts at most once in each share.
- Contact is the first observed active tackle engagement on the holder. Yards measure signed downfield progress of that carrier through the last observed controlled live step before losing the ball, using 0.9144 m per yard. Instant contacts that do not survive a step are outside that sample.
- For plays with the attacking carrier at or beyond the line, count live intervals with a defender's latest position intent aimed at his assigned anchor within 1 cm. Report seconds per zone defender per qualifying play and pooled share of eligible defender-time. This measures the command, independent of physical arrival. BASE_ZONE has nine anchor jobs, ZONE_DROP eleven.

Reproduce the observer with `python3.13 -m audit.native.atlas49e.zones 1 2 3 4`. Run `python3.13 -m audit.native.atlas49e.sample` offline to compare the compressed records, check legality and weights, pin the identities and write [tables.md](atlas49e/tables.md).

## Seed-1 references

**FINAL4_K10_ATLAS_EB3** 50–122

- trace_hash `962f267de8ee1b0e7746f4cde6e1f3aa9628342171afcf503c8dbd0a13c081e6`
- state_hash `ae9adc86e13485b0c517effb61b482a38a3fcfe85dfb076c2600c688b1617ba9`
- config_digest `b537508ca5d6645828aec73d82c38d46c761f21a0959a2f687e03058d28b36be`

**FINAL4_K10_PC4** 42–134

- trace_hash `872f0a3d2cb436d63c438ccfd3e522682af6bd6b3ae49edb2bf30acee884af52`
- state_hash `5e4d3c450eb91a49f52c418822724750e17e32f261c062079eddfaf54a8c9f1b`
- config_digest `2db41c42a7cf532e02509f7e4a343fa24c27a4b2aa41adb9a60771e84fce89f3`

## Manual entries and adaptations

The branch copy at `claude/hp002-audit` commit `dc896b61d3c5ee2efb92b791e44d701c9cc38a39` matched the attachment, SHA-256 `9d3a72ceb42b7f389be67019fdd41a4f82fd35166a6962914dba6a4f86274783`. Pages 9, 96 and 114–131 supply the names, slots and card reads. All seven use `owner_manual`. There are no new `codex_proposed` entries.

### Legal combinations

| PC4 formation | Every restart with a snap | Beyond 10 m | Every regular scrimmage | Regular scrimmage at 10 m |
|---|---|---|---|---|
| BUNCH | FREE, BLOCK, QUICK, FLOOD, CROSS, LANE_IS, LANE_OS, LANE_IW, LANE_OW, Levels Return | VERT | READ, Stretch Counter | JET |
| SPREAD, TRIPS | Same first nine | VERT | READ | JET |
| OPEN | Same first nine | VERT | — | — |

PC4 SET allows FREE and MAN everywhere. Beyond 20 m it also allows ZONE_DROP, Grid, Switch, Cloud, Exchange and Robber. OPEN defence allows FREE and MAN everywhere and BASE_ZONE and ZONE_DROP beyond 20 m. CHECK is against the visible alignment, so SET calls can face any legally drawn offence, preserving simultaneous calls. The left/right split comes from the nine visible rails, with the five-player side numbered inside out first. On irregular OPEN splits the majority by y sets strength and lateral rank supplies the slots. No toss calls. All defence calls retain ARCHER_DEFAULT. The normal FREE fallback and reason logging remain in force.

### Card details

PC4 SET uses the manual's common picture throughout, including the legacy calls in that configuration. It places ten defenders at 6 m and the marker of R at 9 m, or 21 and 24 m on snap40. The old SET used 5.5 and 7 m, or 20.5 and 22 m. S and R retain their legal snap spots. The right-hand Bunch is 45 (N) and the left-hand one 54 (M). The nine slots A–E then F, G, H, J follow the page-9 splits. Defenders 1–11 map to S, R and those nine original marks. PC4 logs the mapping for manual calls.

- **S9, 45/54 Bunch Levels Return.** Targets shallow handovers. B and C run to 4 and 9 m in the same channel 15 m strong. E clears to 12 m depth and 28 m wide. F returns at 2 m and 12 m weak. Other slots block. The quick menu uses the closest believed helper to the midpoint, prioritizing C on a forward step or shallow position and B otherwise, then F. After half the quick window, less than 1 m of visible depth separation leaves only F as the scripted read. Existing frozen-target, lane, range and catch-space filters apply. Routes stop 2 m inside the end line. There is no forced turn after catching, Smash variation or separate F3 play.
- **S10, 45/54 Bunch Stretch Counter.** Targets early pursuit to the strong edge. Show strong until 1 m of lateral displacement or half the quick window. Read the defender nearest 5 m downfield and 10 m weak. A step across, or no perceived weak defender, allows the bend. A frozen lead with a defender there cancels it. D and E sell width. F and G release weak then block after 2 m. B folds when R clears depth or moves over 2 m strong. This is a clearance proxy. A, C, H and S use the existing protection job, J holds width. The strong exit has a short throw to D. Under 1.5 s of possession time the inside aim replaces the fake. These are menu options. The exits reuse carry, pass and block primitives.
- **D2, 10-1-0 Set Grid.** The SET name maps to BASE_ZONE. It retains the snap pair, minimum-travel 3 × 3 anchor assignment, fractions and existing PRISM help. Only the initial SET depths differ. OPEN retains its old BASE_ZONE label. The proposed slide was excluded.
- **D4, 10-1-0 Set Switch.** Targets CROSS. **New approved primitive `comms.switch_call`** uses the same lossless perception latency as run calls. Markers 3 and 8 each need their own observation of A and F closing in a 10 m lateral window. Both take deliveries and an observed crossing with continued movement are required before one reciprocal reassignment. Markers retain original assignments without confirmation. E and J receive a deeper cap. Shouts are scoped to the play and the paired markers. Calls delivered after play end are discarded. A swap records the assignment change. Subsequent movement remains subject to PRISM decisions.
- **D5, 10-1-0 Set Cloud.** Targets FLOOD. E becomes credible at the line, D's helper holds until perceived pass flight, C receives a cap. The cap doubles the ordinary goal-side standoff. Weak short jobs move from 8 to 4 m depth on a believed weak-side ball. H holds depth until reversal. Marker 4 replaces a frozen 6. No unsignalled remirror.
- **D6, 10-1-0 Set Exchange.** Targets READ and Counter. R and E retain their separate marks until delivered control. R's marker covers the inside return on E control. S's marker checks the bend. D's marker carries the deepest seen A–D after E crosses or covers E when 7 is frozen. Ordinary loose-ball pursuit and possession recovery apply.
- **D7, 10-1-0 Set Robber.** Targets short inside routes. Marker 1 gives up direct S coverage to read at 7 m depth. A single central threat within 10 m of centre can draw him on a visible lane or committed pass. S beyond 1 m or two threats restore his direct mark. The nearer inside marker can also take released S from his own tracks. This uses local recognition without an additional shout.

As in the existing layer, the scheme supplies PRISM options, with ordinary ball emergencies and freelance exits. Precise support landmarks, thresholds and transition proxies above are engineering interpretations. The manual's K and Ar advisory cues, named follow-on packages, separate replacement fronts, extra reset communications and scripted film variations are outside this implementation. K and Ar retain their current policies. Missing formation slots trigger the existing fallback. The [tests](../../native/rulebook/test_atlas49e.py) cover both mirrors, actual snap and hold legality, read examples and delayed or stopped crossing conditions. They do not constitute a controlled effectiveness trial of each card's practice drill.


### Controlled reads

[Practice probes](atlas49e/practice.py) use slots from live CHECK setups with controlled belief inputs. [Both mirrors](atlas49e/practice.json) gave the following directive and read results before menu error.

| Card | Probe | Result |
|---|---|---|
| S9 | Helper steps, sinks, then B and C collapse into one level | C, B, F |
| S10 | First step, stationary weak edge, then crossing weak edge | Show, stay strong, bend weak |
| D2 | Snap pair and anchor count | Two MAN jobs and nine anchors |
| D4 | Before, 199 ms, 200 ms with a visible crossing | A/F, A/F, F/A |
| D5 | E stops short then enters the flat | Low job changes from cover to mark. Middle and cap stay assigned. |
| D6 | R controls then E controls | R/E jobs go from MAN/LOCK to COVER/MAN |
| D7 | S stays or releases | Reader then direct mark |

These probe decisions do not measure fake displacement, full reversal drills, film-level recovery timing or the cost of an unmarked snapper. No effectiveness judgement is made.
