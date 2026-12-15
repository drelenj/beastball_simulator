# OWNER BRIEFING

1. **Accomplished.** Added all 22 attack cards to PC6 and built EB5's prior from all 210 games of PC5 run 49394881781. The default remains FINAL4_K10.
2. **What Native can do now.** Teams can call each card from its own formation on both mirrors and restart types. Handlers can take a pressure exit. Named continuations can transfer the next read on secure control.
3. **Unproven.** Four PC6 and two EB5 games are engineering samples. The PC6 sample contains no frozen-job skips. Synthetic tests cover that branch. Practice scenes do not establish every human practice outcome.
4. **Blocking.** No outstanding blocker to running the pinned configurations. Defensive answers remain outside this phase.
5. **Recommended action.** Lead review of the recorded decisions and card translations before separate league measurements. No keep decision here.

## Scope and source

Built on ffc9de459aecb28a99cff70c0a1d0b55ce3d38be. Engine and table commit 9e449be, practice evidence 535628f, identity pins 9d4f1d403ae55a0055f969cc2df02d1cba999fce. CPython 3.13.5 on the 10-foot workbook, SHA-256 6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5.

|Component|Status|Evidence|
|---|---|---|
|PC5 prior v5 and both-adaptive EB5|DESIGN COMPLETE / IMPLEMENTED / TESTED|Source, schedule, checksum and two games|
|PC6 attack cards and role jobs|DESIGN COMPLETE / IMPLEMENTED / TESTED|22 builder checks, 88 live mirror and restart combinations, four games|
|Continuation, pressure, quick timing, last tackle and frozen exits|IMPLEMENTED / TESTED|Synthetic and live fixtures, with practice limits below|

The new switch is `playbook22_attacks`. PC6 adds it to PC5. EB5 retains the PC5 domain with both adaptive coaches at 100 and the v5 table. Both inherit `zone_pursuit` from the specified PC5 switch set. Its implementation and default are unchanged. No new defensive calls or coach information are provided. Handler decisions are omitted from the public history. Both dispatch choices are in the branch soak workflow.

## Prior v5

The [source reader](atlas50b/prior.py) streams commit 85dbb0967d1d5ad1ff4606d81cf04497f68847ba on soak-results/FINAL4_K10_PC5-49394881781. It checks the schedule IDs, teams, seeds and configuration. The existing builder produced 40,011 snaps and 23,714 joint cells. The [table](atlas50b/prior-v5.json) SHA-256 is `95a651c449c66976177ec2773cb80e9280e23efa91c17164655f119b1b1dc3df`.

|Side|Groups ≥30|Between variance|Sampling variance|τ²|N0|
|---|---:|---:|---:|---:|---:|
|Offence|34|0.055392|0.062863|0|null (infinite)|
|Defence|364|0.028994|0.025173|0.00382113|636.220160|

Both use per-play variance 2.431083. The existing estimator floors the variance difference at zero. The zero case preserves the prior mean for the offence, with opponent scouting still active.

## Practice and records

- [100 practice scenes](atlas50b/practice.json) use median teams at midfield with both mirrors against SET-MAN and SET-FREE, plus 12 controls. The controls vary Mesh depth, Switch and Leak delay, Scissors outside-pair delay, Sail bridge availability and Screen support. These changes are confined to the practice harness. Defender first steps and late leverage are exercised as synthetic perceived tracks in [the tests](../../native/rulebook/test_atlas50b.py) where feasible. No defender was forced to lose a rep.
- [54 boundary scenes](atlas50b/stress.json) use the attacking 10 on the last tackle with no Archer budget. At three seconds left there were 34 stationary, two staged and eight cancelled starts. With 100 ms left all ten motion starts were cancelled. The 18 cancelled starts ended on the clock. No snap violations were recorded.
- The one PC6 card without a read was Dagger. A loose ball ended its script and the play ended on a boundary turnover. One late-motion fallback occurred in each sample. Both were existing READ calls, 45 Trips M in PC6 seed 3 and 36 Spread N in EB5 seed 2. Both ran FREE.
- The raw evidence includes named box scores and per-call telemetry. The PC6 sample covers all 22 cards. The 106 calls had 31 first, 15 counter, 59 exit and one unread as the last logged branch. Counting all 641 handler decisions gives 212 first, 78 counter and 351 exit. No frozen skips were logged.

## Gates

|Gate|Result|Evidence|
|---|---|---|
|a Full suite|PASS|[1,367 passed and 23 subtests passed](atlas50b/suite.txt), 3,504.53 seconds|
|b Existing references|PASS|[15 live preflights](atlas50b/preflight.txt) checked scores, traces, states and config digests. [Six legacy rows](atlas50b/legacy.txt) matched byte for byte. All 18 prior identity entries are unchanged. FINAL3_K10_RH uses FINAL4_K10's switches. Archived FINAL2_K10_CL and FINAL2_K10_RB345 pins were preserved without replay.|
|c Builder checks|PASS|137 focused cases including 88 live alignment and execution cases, one per card, mirror and restart. Both linked control and intercepted continuation paths, pressure exit and public freeze cues tested.|
|d Sample|PASS|[Four PC6](atlas50b/one/games/) and [two EB5 games](atlas50b/eb/games/) with named boxes and play calls. See the tables below.|
|e Lane determinism|PASS|[Four-lane PC6](atlas50b/four/games/) and [four-lane EB5](atlas50b/eb4/games/) compressed bytes matched the respective one-lane records on all six comparisons.|
|f Completion|PASS|All six games and six replays reached final with invariants passed. No watchdog failures.|

Evidence commit 88df371e47047cd1e6a533aabb2e5bb14632f58f. From the repository root, run `python3.13 -m audit.native.atlas50b.report` to verify file equality and reproduce [TABLES.md](atlas50b/TABLES.md). Use `bash audit/native/atlas50b/sample.sh` on empty sample directories to simulate again. The [practice](atlas50b/practice.py) and [stress](atlas50b/stress.py) modules run independently. The early four-lane collection checked file counts before all serial games were ready. The final aggregation was run after completion and compared with the saved table.

## Sample tables

### PC6 games

| Seed | Garvian | Ala | Calls | Cards | Fallbacks | Steps |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 68 | 89 | 169 | 32 | 0 | 31249 |
| 2 | 66 | 151 | 191 | 24 | 0 | 32965 |
| 3 | 106 | 99 | 178 | 24 | 1 | 32266 |
| 4 | 66 | 113 | 180 | 26 | 0 | 32045 |

Fallbacks by side and reason {('offence', 'late_motion'): 1}

### PC6 called cards

Both mirrors pooled. The three branch columns count all handler decisions including repeat reads. Skips count distinct frozen jobs per call. Unread means no handler decision was logged.

| Page | Card | Calls | Per team-game ± SE | First | Counter | Exit | Skips | Unread |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 45 Bunch Mesh | 4 | 0.500 ± 0.204 | 7 | 0 | 1 | 0 | 0 |
| 11 | 45 Bunch Orbit | 5 | 0.625 ± 0.473 | 19 | 3 | 6 | 0 | 0 |
| 13 | 45 Spread Stick | 8 | 1.000 ± 0.289 | 7 | 4 | 12 | 0 | 0 |
| 14 | 45 Spread Dagger | 5 | 0.625 ± 0.315 | 1 | 4 | 2 | 0 | 1 |
| 16 | 45 Trips Flood | 5 | 0.625 ± 0.375 | 0 | 0 | 43 | 0 | 0 |
| 17 | 45 Trips Return | 6 | 0.750 ± 0.144 | 15 | 1 | 15 | 0 | 0 |
| 19 | 45 Stack Switch | 2 | 0.250 ± 0.144 | 0 | 4 | 2 | 0 | 0 |
| 20 | 45 Stack Leak | 7 | 0.875 ± 0.239 | 0 | 0 | 72 | 0 | 0 |
| 22 | 45 Split Divide | 5 | 0.625 ± 0.315 | 27 | 0 | 22 | 0 | 0 |
| 23 | 45 Split Wheel | 5 | 0.625 ± 0.125 | 5 | 9 | 4 | 0 | 0 |
| 25 | 36 Bunch Wedge | 6 | 0.750 ± 0.144 | 31 | 0 | 10 | 0 | 0 |
| 26 | 36 Bunch Sweep | 1 | 0.125 ± 0.125 | 10 | 1 | 0 | 0 | 0 |
| 28 | 36 Spread Seam | 5 | 0.625 ± 0.239 | 0 | 27 | 20 | 0 | 0 |
| 29 | 36 Spread Mirror | 5 | 0.625 ± 0.239 | 7 | 0 | 2 | 0 | 0 |
| 31 | 36 Trips Sail | 5 | 0.625 ± 0.239 | 1 | 0 | 21 | 0 | 0 |
| 32 | 36 Trips Glance | 8 | 1.000 ± 0.408 | 8 | 21 | 49 | 0 | 0 |
| 34 | 36 Stack Scissors | 5 | 0.625 ± 0.125 | 2 | 0 | 29 | 0 | 0 |
| 35 | 36 Stack Screen | 4 | 0.500 ± 0.204 | 28 | 0 | 13 | 0 | 0 |
| 37 | 36 Split Power | 5 | 0.625 ± 0.375 | 36 | 0 | 24 | 0 | 0 |
| 38 | 36 Split Boot | 5 | 0.625 ± 0.315 | 8 | 2 | 0 | 0 | 0 |
| 40 | 36 Twin Channel | 3 | 0.375 ± 0.125 | 0 | 0 | 3 | 0 | 0 |
| 41 | 36 Twin Relay | 2 | 0.250 ± 0.144 | 0 | 2 | 1 | 0 | 0 |

Totals by counter {'calls': 106, 'counter': 78, 'exit': 351, 'first': 212, 'skips': 0, 'unread': 1}

Last logged branch per card call {'counter': 15, 'exit': 59, 'first': 31, 'unread': 1}

Script endings {'dead_ball': 10, 'loose': 3, 'loss': 1, 'release': 59, 'timeout': 33}

### EB5 games

| Seed | Garvian | Ala | Calls | Cards | Fallbacks | Steps |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 62 | 73 | 200 | 0 | 0 | 34995 |
| 2 | 54 | 157 | 207 | 0 | 1 | 34505 |

Fallbacks by side and reason {('offence', 'late_motion'): 1}

### EB5 call shares

Only observed labels appear. Other legal choices had zero executions. Both shares use the executed call after any fallback.

| Field | Call | Count | Pooled | Mean game % ± SE |
| --- | --- | --- | --- | --- |
| formation | 36 Bunch | 42 | 10.32% | 10.306 ± 0.806 |
| formation | 36 Split | 78 | 19.16% | 19.229 ± 3.771 |
| formation | 36 Spread | 92 | 22.60% | 22.636 ± 1.864 |
| formation | 36 Stack | 20 | 4.91% | 4.915 ± 0.085 |
| formation | 36 Trips | 9 | 2.21% | 2.199 ± 0.699 |
| formation | 36 Twin | 31 | 7.62% | 7.589 ± 1.589 |
| formation | 45 Bunch | 27 | 6.63% | 6.649 ± 0.851 |
| formation | 45 Split | 49 | 12.04% | 11.979 ± 3.479 |
| formation | 45 Spread | 42 | 10.32% | 10.339 ± 1.161 |
| formation | 45 Trips | 7 | 1.72% | 1.725 ± 0.275 |
| formation | OPEN | 10 | 2.46% | 2.432 ± 1.432 |
| play | 54 Bunch Levels Return | 11 | 2.70% | 2.716 ± 0.784 |
| play | BLOCK | 43 | 10.57% | 10.539 ± 1.539 |
| play | CROSS | 29 | 7.13% | 7.132 ± 0.368 |
| play | FLOOD | 6 | 1.47% | 1.466 ± 0.466 |
| play | FREE | 10 | 2.46% | 2.458 ± 0.042 |
| play | JET | 3 | 0.74% | 0.750 ± 0.750 |
| play | LANE_IS | 27 | 6.63% | 6.589 ± 2.589 |
| play | LANE_IW | 15 | 3.69% | 3.691 ± 0.309 |
| play | LANE_OS | 2 | 0.49% | 0.492 ± 0.008 |
| play | LANE_OW | 69 | 16.95% | 16.912 ± 2.412 |
| play | QUICK | 26 | 6.39% | 6.399 ± 0.601 |
| play | READ | 90 | 22.11% | 22.153 ± 2.347 |
| play | VERT | 76 | 18.67% | 18.704 ± 1.796 |
| posture | 10-1-0 Set | 296 | 72.73% | 72.740 ± 0.760 |
| posture | BASE | 19 | 4.67% | 4.674 ± 0.326 |
| posture | OPEN | 65 | 15.97% | 15.929 ± 2.429 |
| posture | STRENGTH | 27 | 6.63% | 6.657 ± 1.343 |
| scheme | 10-1-0 Set Cloud | 1 | 0.25% | 0.250 ± 0.250 |
| scheme | 10-1-0 Set Exchange | 15 | 3.69% | 3.691 ± 0.309 |
| scheme | 10-1-0 Set Grid | 4 | 0.98% | 0.992 ± 0.508 |
| scheme | 10-1-0 Set Robber | 18 | 4.42% | 4.432 ± 0.568 |
| scheme | 10-1-0 Set Switch | 11 | 2.70% | 2.742 ± 2.258 |
| scheme | BASE_ZONE | 6 | 1.47% | 1.458 ± 0.958 |
| scheme | CHECK | 46 | 11.30% | 11.331 ± 1.669 |
| scheme | FREE | 255 | 62.65% | 62.617 ± 2.117 |
| scheme | MAN | 51 | 12.53% | 12.488 ± 2.488 |
| resolved_front | 10-1-0 Set | 296 | 72.73% | 72.740 ± 0.760 |
| resolved_front | 4-4-3 Anchor Match | 1 | 0.25% | 0.242 ± 0.242 |
| resolved_front | 4-4-3 Hinge Carry | 18 | 4.42% | 4.432 ± 0.568 |
| resolved_front | 5-3-3 Over (no exchange) | 8 | 1.97% | 2.000 ± 2.000 |
| resolved_front | 5-3-3 Tilt Lock | 19 | 4.67% | 4.657 ± 0.657 |
| resolved_front | OPEN | 65 | 15.97% | 15.929 ± 2.429 |

SE uses the sample SD across games divided by the square root of the game count.

## Field Manual V2.2 attack implementation

Source is the owner PDF on claude/hp002-audit at c71105b2a6809ef2727108301f7492681e5e7f7e. The implementation uses pp. 2 and 43 and the written attack halves. No rust defensive answers were added.

### Shared implementation choices

- **Placement and motion, p. 2.** All cards use the matching 50a sheet on both restarts and both mirrors. The five motion cards reuse the existing behind-R READ runway and legal in-stride exchange checks. Their timing uses the sheet's assigned letter, including F for Sweep. An expired play clock can stop the play before staging. No extra time is granted.
- **Jobs and timing, p. 2.** The snap starts a four-second maximum. Field jobs use the existing neutral-strip hold, then PRISM support, block, lead, seal and double options. A step or delay is one personal decision interval measured from hold release. Quick reads use 1,500 ms from snap for Mesh, Stick, Mirror, Glance and Scissors. An unresolved cue can be rescanned up to that limit. A quick window limits the decision, not flight completion. S aims two metres behind perceived R, shaded five metres weak on Flood and Sail. K uses the existing central two-metre cover position unless saving. Ar waits or lets down while the attack owns the ball. The clock on the scripted field jobs does not suspend protection against a turnover.
- **Recognition and pressure, pp. 2, 43.** In place of human recognition, relative order models trail, signed velocity models closing, retreat and widening, and inside leverage uses distance to the central axis. Relative proximity is a proxy for following a mark. These cues use the handler's tracks with the original public mark numbers. A missing track cannot identify a matching defender. Pressure invokes the exit when minimum believed time to contact is less than release time, plus one own decision interval if still waiting for a cue. A public red indicator on the named job invokes the exit. Other frozen targets are skipped. If a frozen job is itself the only exit, the handler protects.
- **Open path and points, p. 2.** A route is a sequence of targets. A straight clear aims through the available depth. Landmarks are clipped to 1–99 in x and 5–95 in y before normal locomotion. Unspecified shallow routes, widths and bends are explicit coordinates in Script.wing. A pass uses the perceived target led over release and flight, requiring legal range, own-zone legality and nonnegative arrival clearance. Carries check boundary risk and free run. With no safe action the menu includes protection. On tackle count two, available positive-value shot, stretch and mouth options worth at least the score deficit get priority in the menu. This uses the rulebook scoring band rather than predicting future releases. Ratings still determine menu error.
- **Continuation, pp. 2, 43.** The ordinary script ends at release, loss, loose ball, dead ball or timeout. Four explicit links survive a first pass only to the named player. R becomes a central outlet two metres behind the line. The next handler receives no scripted read until control. A different catch or turnover terminates the chain. Subsequent release ends it. This is a bounded continuation, not an arbitrary sequence of later possessions.
- **Practice limits, p. 43.** The median scenes log control, release and handoff times, observed gap to the nearest active opponent and body speed at the step containing control. They do not impose a numerical definition of a clean turn, free step or coverage win. Defender reactions in full scenes remain autonomous. Specific leverage changes are tested with constructed perceptions where feasible. No defender counter tags, forced defender behaviour, human practice success rates or delayed defensive exchanges are included.

### Card entries and approximations

Widths below are signed metres from centre toward strength. The role-to-slot mapping reflects with the offence. Depth is measured from scrimmage. Each row describes an implementation choice on that card, including qualitative instructions with no coordinate in the text.

|Page and card|Line and request|Implemented representation|
|---|---|---|
|10 · 45 Bunch Mesh|Assignments and counter, stagger the crossing and turn under a trade|A and F aim to opposite inside widths at depths 3 and 6. Two proximity comparisons stand in for a trade. Underneath is the centre, then S.|
|11 · 45 Bunch Orbit|First read and exit, read 8 and wait for A to finish protection|E runs the timed exchange. Closing without widening licenses a give only through the stride test. A breaks at 3 m on a keep.|
|13 · 45 Spread Stick|Assignments and counter, settle B and continue C into the flat|B holds at 5 m and C aims at width 40 at 2 m. A blocked flat uses the strong inside channel or S.|
|14 · 45 Spread Dagger|Assignments and read, clear before the dig, short B curl|D stems vertically to 11 m before cutting to width 13. B turns back at 4 m to depth 2. Retreat by 5 proxies the clear.|
|16 · 45 Trips Flood|First read and exit, clear C depth and return toward J|The three specified levels are literal. Trailing 5 and pass clearance proxy open depth. The S link reads J only on control. The old FLOOD key remains distinct from Flood.|
|17 · 45 Trips Return|Assignments and counter, inside screens and J's return|F and G use legal inside seals. J returns to 4 m after reaching 11 m. H is available when 11 drives.|
|19 · 45 Stack Switch|Assignments and first read, delayed seam and two defenders following C|D delays one interval. C and D split to widths 38 and 22. Relative proximity distinguishes chasing from trading.|
|20 · 45 Stack Leak|Assignments and counter, J pauses and turns underneath|J holds at depth −4 for one interval and cuts inside at 3 m. The strong fallback uses width 15.|
|22 · 45 Split Divide|Assignments, cross safely behind R and cancel on retreat|F waits for a possession cue and aims behind perceived R before folding. Retreat behind R's original depth cancels the fold.|
|23 · 45 Split Wheel|Assignments and first read, curved swing and upfield lead|F uses two linear legs with the upfield turn near weak width 18. The pass leads current motion, without assuming a future turn.|
|25 · 36 Bunch Wedge|Assignments, one shared seal then D releases|C and D use the same DOUBLE target job. D releases on observed engagement. G opens on R control as a weak outlet.|
|26 · 36 Bunch Sweep|First read and counter, late 8 and E returning|8 still on the strong side and 9 closing proxy the give cue. E can turn back at 7 m after the keep.|
|28 · 36 Spread Seam|First read and exit, retreat above D and recycle via G|Retreat by a deep marker with 6 trailing permits the cross. G offers a return after one protection interval.|
|29 · 36 Spread Mirror|First read and K/Ar, change sides and identify nearest return|R waits an own interval from control for the strong scan. The nearer perceived A or G is the vulnerable outlet.|
|31 · 36 Trips Sail|Assignments and exit, fourth option inside and recycle through S|C sets at width 21 under the three prescribed levels. F runs the flat. The S link can continue to J.|
|32 · 36 Trips Glance|First read and counter, quick glance after declining the give|A keep precedes the J window. No late scripted diagonal after 1.5 s. Inside leverage sends R back to width 5.|
|34 · 36 Stack Scissors|Assignments and exit, two staggered exchanges and avoid a late diagonal|D and F each wait their own interval. The inner cuts use widths 20 and 32 at depths 7 and 11.|
|35 · 36 Stack Screen|Assignments and exit, time support to F control and recycle under pressure|D and E switch from short routes to legal seals only on perceived F possession. F takes a live turn unless 7 or pressure calls for S.|
|37 · 36 Split Power|Assignments and counter, stagger the second lead and wait for G to clear R|A leads at width 18 and D delays one interval to width 27. The G exit waits for G to cross the centre.|
|38 · 36 Split Boot|Assignments and exit, separate rollout and runner|A starts four metres deep. R's rollout targets width 14 opposite motion. B and C occupy depth 2 and 9 on width 20.|
|40 · 36 Twin Channel|First read and exit, beat help to the opening|R compares own arrival at depth 4 and width 19 with the earliest perceived defender. J holds width. C and D seal after one interval.|
|41 · 36 Twin Relay|First read and counter, hand the read to B or reset inside|Only a secure B catch transfers the choice of E or D. R becomes an outlet. The inside reset is a central carry if legal, otherwise protection.|

The 54 and 63 versions use the same rows after reflection. No new proposed concepts are included.

## Garvian Guardians vs Ala Apex, seed 1

### FINAL4_K10_ATLAS_EB5

Score 62 – 73

- trace_hash `0135a33975074079fe09e2083da9c1f52f03c4861d2bad4fc1959b15003a66a2`
- state_hash `8ff660d77a4cd335ee59075179d0e146c75a7909e021d1650921f8b2bbd94413`
- config_digest `7f0231ed1038dc71ea8447729b6cdf9cfeef7e1edbc2797208cc18398ddb1995`

### FINAL4_K10_PC6

Score 68 – 89

- trace_hash `2ff902a44c1ebe54147922ec33be46dc22300611fcd2c0d635ee36e31c209a87`
- state_hash `251806b934a311b8a0807c76ed2fd5e9f20d1cf74b5094ff1e3e18c37177d0ef`
- config_digest `b1ff92364116e4176cd19f37853181dcdd42d6d7862f9efc2fb4fe971c3f1b4b`
