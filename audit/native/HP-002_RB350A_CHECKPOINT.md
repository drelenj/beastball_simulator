# OWNER BRIEFING

1. **Accomplished.** Built the fourth league prior from 210 PC4 games. Implemented the 11 formation sheets and four defensive fronts, including short-field placement and the specified Over version without exchanges.
2. **What Native can do now.** EB4 calls the previous playbook adaptively. PC5 samples the new formations and resolves a blind defensive choice from the visible alignment. It records who moved, the snap landmark, both calls and any fallback.
3. **Unproven.** The four games cover one pairing. They do not establish league effects or coach calibration. Keeper warnings, delayed paired exchanges, Tight and phase-two concepts are absent. The approximations below matter for review.
4. **Blocking.** No outstanding run failures. One PC5 motion fell back to FREE and three timed calls ended on the play clock before a snap.
5. **Recommended action.** Claude can inspect the four cancelled starts, the specialist cues and the matched zone observations before dispatching the pinned configurations.

## RB-3.50a gates

DESIGN COMPLETE / IMPLEMENTED / TESTED for the phase-one scope with the adaptations listed below.

| Gate | Result | Evidence |
|---|---|---|
| a | PASS | [Full suite](atlas50a/suite.txt), 1,230 tests and 23 subtests. An initial test compared different spellings of the defence key. The corrected test compares both underlying role maps and the full suite was rerun. |
| b | PASS | [Six legacy rows](atlas50a/legacy.txt) byte-identical. [13 live preflights](atlas50a/preflight.txt) matched score, trace, state and config digest. Previously pinned rows unchanged. |
| c | PASS | 113 phase-one cases in the suite. All sheets, staggered depths, directions, mirrors, front tables, timed runners, lane and neutral-zone checks, compressed 10 m rows, snap-40 motion, mirror audit, prior and pursuit. |
| d | PASS | [Four PC5 games](atlas50a/one/games), [four pursuit-off controls](atlas50a/before/games) and the [EB4 reference](atlas50a/eb/games) all final with invariants passed. |
| e | PASS | All four [PC5 replays](atlas50a/four/games) and the [EB4 replay](atlas50a/eb4/games) byte-identical as compressed game records with four-way sharding. |
| f | PASS | No hang or watchdog failure. |

Historical preflights used FINAL2_K10, FINAL3_K10, FINAL4_K10, PC, ATLAS, ATLAS_AR, PC2, ATLAS_EB, ATLAS_EB_AR, PC3, ATLAS_EB2, PC4 and ATLAS_EB3. FINAL3_K10_RH shares the FINAL4_K10 engine switches. Archived rows from earlier engine versions were preserved without replay.

## Scope and reproducibility

Branch `codex/rb-3-50a` starts at `8fe9efa9ab647af2c813344e93bb22759c838827`. Implementation `09c9b604f509d60e28319c17a5ec799b470c23c5`. CPython 3.13.5. Default remains FINAL4_K10. Both new names are selectable in the soak workflow. No league evaluation launched here.

The [manual](https://github.com/drelenj/beastball_simulator/blob/425f976/audit/native/atlas/Beastball-Playbook-v2.2.pdf) came from `claude/hp002-audit`, revision `425f976`, SHA-256 `9d3a72ceb42b7f389be67019fdd41a4b82fd35166a6962914dba6a4f86274783`. [Expected placement data](atlas50a/pages.json) are separate extractions of the PDF rows in page order. [Live tests](../../native/rulebook/test_atlas50a.py) check the formation hook and [phase-one code](../../native/rulebook/book22.py).

### Prior v4

[PC4 run 49311671244](https://github.com/drelenj/beastball_simulator/actions/runs/49311671244), branch `soak-results/FINAL4_K10_PC4-49311671244`, source commit `9f274c781e1b465135bf953c40b27990fcab9877`. All 210 scheduled games were final with invariants passed. [Build script](atlas50a/prior.py) checks IDs, teams, seed and config and uses the existing ATLAS estimator. There are 40,579 snaps and 6,696 joint cells including pooled entries. [Prior v4](atlas50a/prior-v4.json) is checked before kickoff against SHA-256 `ea2bd57ff88dffadcf3b36d83a7808f2f7c5e1d7e08af106d45e1f21f4f3a4ef`. Run `python3.13 -m audit.native.atlas50a.prior` with the results commit fetched.

| Side | Groups with n ≥ 30 | Play variance | Between-group variance | Sampling variance | τ² | N0 |
|---|---:|---:|---:|---:|---:|---:|
| Offence | 730 | 2.260718 | 0.059463 | 0.058533 | 0.00093065 | 2429.1832 |
| Defence | 312 | 2.260718 | 0.020793 | 0.020207 | 0.00058597 | 3858.0987 |

EB4 uses two rating-100 coaches, the PC4 domain and the v4 weights. The previous estimator groups offence by formation and play. The existing S9/S10 names already contain the side, so their two variants have distinct keys. No PC5 formations or pursuit in EB4.

### Mirror audit

Levels Return has mirrored assignments and landmarks. S, A, D, G, H and J block. R reads B/C with F returning. Relative to the line and centre, B runs to (+4, ±15), C to (+9, ±15), E to (+12, ±28) and F to (+2, ∓12), clipped at the same end-line limit. The helper cue is at (+6.5, ±15). The mirrored tests compare actual jobs and coordinates for both attack directions. This is a check of play design, not of equal stochastic outcomes. PC4 used world-y N/M even for a team attacking toward x=0. PC5 reflects that mapping for the reverse attack. The prior and historical replay labels remain as recorded.

## Calls, placement and manual adaptations

PC5 carries the formation family and the N/M draw separately. The display number is computed looking downfield. The lateral coordinate is 50 + attack sign × mirror sign × (sheet y − 50), with N positive. S and R stay at y 50. Labels A B C D E F G H J are bound from strength inside out, then weakness inside out. Defender numbers index S, R, then those nine marks. K and Ar retain their specialist roles. OPEN retains rule-only placement. The new records include the requested and executed triples, display names, marks, posture, resolved front, motion and fallback fields. Existing call identifiers and digests remain intact.

| Pages | Sheets and mirrors | Timed runner | Depth exceptions to 1 m |
|---|---|---|---|
| 9, 12, 15 | 45/54 Bunch, Spread, Trips | E, B, B | None |
| 18, 21 | 45/54 Stack, Split | D, A | Stack D/J 4 m, Split A/F 4 m |
| 24, 27, 30 | 36/63 Bunch, Spread, Trips | F, B, B | None |
| 33, 36, 39 | 36/63 Stack, Split, Twin | D, A, B | Stack D/F/J 4 m, Split A/G 4 m, Twin B/E 3 m |

45 Spread is unchanged at y 55/63/71/80/90 and 45/36/24/10, all 1 m back. The earlier Bunch and Trips tables also agree. All eleven sheets use the manual tables, with reflected landmarks on the other side.

- **Legal offensive pairs.** All sheets and OPEN allow FREE, BLOCK, LANE_IS/OS/IW/OW, QUICK, CROSS and FLOOD. VERT requires distance >10 m. All eleven authored sheets also allow READ on scrim and snap-40 and JET on a 10 m scrim. Only 45/54 Bunch adds Levels Return and, on scrim, Stretch Counter. The additional strong runner on 36/63 changes the outer three FLOOD slots and outermost CROSS slots. OPEN keeps the existing ranked-rail jobs. No phase-two concepts.
- **Legal defensive pairs.** OPEN and 10-1-0 Set allow FREE and MAN. Beyond 20 m they also allow Grid (BASE_ZONE on OPEN) and ZONE_DROP. Set adds Switch, Cloud, Exchange and Robber beyond 20 m. BASE and STRENGTH each take CHECK on every restart. ARCHER_DEFAULT remains the budget plan. For scrim at 10 m, scrim >10 to 20 m, scrim >20 m and snap-40, the counts of offence/defence choices including mirrors are 264/6, 266/6, 266/14 and 264/14.
- **Page 2 and formation sheets.** At a timed exchange the nominated runner stages on his rail 2 m behind R, then aims at y 55 or 45 at staging depth. R is 5 m back or 10 m on snap-40. The snap uses the existing physical tolerances of 0.2 m depth and 0.06 m lateral. Maximum lateral error at release in the 69 staged cases was 0.05967 m. Only after initiation does the crossing command run. JET crosses laterally. READ keeps its existing diagonal through the mesh, so the post-snap path need not stay behind R. The carrier still reads on secure control. The quick-pass window remains the existing 1.5 s from control. Existing concepts retain their own release, stop and exchange timers. S keeps his existing concept job instead of adding a new trailing route. The spot clamp leaves room to stage. A missed motion window uses the existing four-second duration from staging or the last timing tick of the play clock for a FREE fallback. An expiry or end before release also counts as cancelled.
- **Pages 3–4 and 96.** Coaches choose blind. CHECK reads the visible rails after both calls. Against OPEN the majority side determines strength and six or more on one side selects the six-strong family, with remaining ties resolved by rail rank and ID. OPEN does not require the authored y limits. Set matches marks at 6/9 m or 21/24 m. The four new fronts use the exact depth rows 6/10/15 m or 21/25/30 m. Short fields use thirds from the neutral edge to one metre short of goal, yielding 6.33/7.67/9 m at 10 m. Existing lane, offside, hold, contact, lost-grip and Keeper Zone judges remain authoritative. Tight and delayed pattern exchanges are deferred.
- **Pages 5–8.** BASE resolves to Anchor Match or Hinge Carry. STRENGTH resolves to Tilt Lock or Over (no exchange). These are numbered individual assignments. Anchor 3/4/8 use outside leverage and 6/7/11 cap. Tilt 2 takes R from strength, 7/10/11 cap and beaten underneath defenders recover inside. Hinge 6/8 cap and 9–11 retain the weak marks. The engine approximates transient Anchor/Hinge help by a perceived outside carrier in the MAN help band and a return-time comparison against the original mark's travel to the cushion. Press, recovery, marking and release are PRISM choices. There is no synchronized rush controller. Over has the table geometry and original man tracking only, with no pair exchanges. The general fronts have no fixed zone rows.
- **K and Ar, pages 5–8.** K keeps the normal central tracking and shot reaction. The sport has no general Keeper-to-defender warning protocol, so there is no new spoken deep-runner, split or weak-depth signal. Archer preferences filter already legal nominations before normal menu selection. Anchor saves against a goal-side marker within help distance and prefers a free carrier beyond 2. Tilt uses downfield movement beyond 9 on the weak side. Hinge uses a carrier between 4 and 5 and outward velocity for sideline-facing. Those are belief proxies for clean turns and facing. Over has no failed or confirmed exchanges to cue a preference. No budget or accuracy changes.
- **Pursuit.** On PC5 zone jobs, use the first intersection of the carrier's believed velocity ray and the existing 10 m anchor disc. Compare entry time with teammates' estimated arrival at that point from their tracks, among teammates whose assigned discs currently contain the carrier. With no such help the deadline is infinite. An earlier entry yields pursuit, handing close pressure back to the ordinary menu. Otherwise a previous perceived receiver inside the disc retains priority over a nearer newcomer until exit or a perceived throw elsewhere. One defender can mark one receiver. Overlapping zones do not add a new exchange protocol. Dynamic manual guard points use the same zone rule, with no inferred private anchors for teammates.
- **Page 43.** Placement and the prescribed sample are covered here. Post-release continuations, later concept pairs, Tight, delayed pair exchanges, full practice matrices and coach calibration are outside phase one.

### PC5 games

| Seed | Garvian | Ala | Calls | Staged | Stationary | Cancelled | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 82 | 102 | 208 | 11 | 196 | 1 | 0 |
| 2 | 83 | 144 | 205 | 17 | 187 | 1 | 0 |
| 3 | 105 | 124 | 191 | 19 | 171 | 1 | 0 |
| 4 | 89 | 103 | 206 | 22 | 183 | 1 | 1 |

### Calls per team-game

| Dimension | Entry | Total | Mean ± SE |
| --- | --- | --- | --- |
| display_formation | 36 Bunch | 24 | 3.000 ± 1.021 |
| display_formation | 36 Split | 31 | 3.875 ± 0.473 |
| display_formation | 36 Spread | 36 | 4.500 ± 0.736 |
| display_formation | 36 Stack | 32 | 4.000 ± 0.612 |
| display_formation | 36 Trips | 30 | 3.750 ± 0.661 |
| display_formation | 36 Twin | 33 | 4.125 ± 0.657 |
| display_formation | 45 Bunch | 49 | 6.125 ± 1.087 |
| display_formation | 45 Split | 44 | 5.500 ± 0.456 |
| display_formation | 45 Spread | 39 | 4.875 ± 0.554 |
| display_formation | 45 Stack | 38 | 4.750 ± 0.777 |
| display_formation | 45 Trips | 27 | 3.375 ± 0.657 |
| display_formation | 54 Bunch | 30 | 3.750 ± 1.299 |
| display_formation | 54 Split | 39 | 4.875 ± 0.515 |
| display_formation | 54 Spread | 37 | 4.625 ± 0.774 |
| display_formation | 54 Stack | 34 | 4.250 ± 0.433 |
| display_formation | 54 Trips | 31 | 3.875 ± 0.966 |
| display_formation | 63 Bunch | 30 | 3.750 ± 1.051 |
| display_formation | 63 Split | 38 | 4.750 ± 0.878 |
| display_formation | 63 Spread | 32 | 4.000 ± 0.791 |
| display_formation | 63 Stack | 26 | 3.250 ± 0.433 |
| display_formation | 63 Trips | 31 | 3.875 ± 0.966 |
| display_formation | 63 Twin | 35 | 4.375 ± 0.427 |
| display_formation | OPEN | 64 | 8.000 ± 0.935 |
| fallbacks | offence late_motion | 1 | 0.125 ± 0.125 |
| formation | 36 Bunch | 54 | 6.750 ± 0.323 |
| formation | 36 Split | 69 | 8.625 ± 0.554 |
| formation | 36 Spread | 68 | 8.500 ± 0.866 |
| formation | 36 Stack | 58 | 7.250 ± 0.661 |
| formation | 36 Trips | 61 | 7.625 ± 0.427 |
| formation | 36 Twin | 68 | 8.500 ± 0.612 |
| formation | 45 Bunch | 79 | 9.875 ± 1.599 |
| formation | 45 Split | 83 | 10.375 ± 0.625 |
| formation | 45 Spread | 76 | 9.500 ± 0.866 |
| formation | 45 Stack | 72 | 9.000 ± 1.061 |
| formation | 45 Trips | 58 | 7.250 ± 1.109 |
| formation | OPEN | 64 | 8.000 ± 0.935 |
| play | 45 Bunch Levels Return | 3 | 0.375 ± 0.125 |
| play | 45 Bunch Stretch Counter | 2 | 0.250 ± 0.144 |
| play | 54 Bunch Levels Return | 4 | 0.500 ± 0.354 |
| play | 54 Bunch Stretch Counter | 4 | 0.500 ± 0.204 |
| play | BLOCK | 72 | 9.000 ± 0.736 |
| play | CROSS | 73 | 9.125 ± 1.248 |
| play | FLOOD | 96 | 12.000 ± 1.275 |
| play | FREE | 64 | 8.000 ± 1.354 |
| play | JET | 12 | 1.500 ± 0.289 |
| play | LANE_IS | 61 | 7.625 ± 1.214 |
| play | LANE_IW | 78 | 9.750 ± 1.479 |
| play | LANE_OS | 73 | 9.125 ± 0.747 |
| play | LANE_OW | 63 | 7.875 ± 0.826 |
| play | QUICK | 84 | 10.500 ± 1.208 |
| play | READ | 60 | 7.500 ± 0.866 |
| play | VERT | 61 | 7.625 ± 1.248 |
| posture | 10-1-0 Set | 427 | 53.375 ± 2.410 |
| posture | BASE | 74 | 9.250 ± 1.199 |
| posture | OPEN | 228 | 28.500 ± 2.354 |
| posture | STRENGTH | 81 | 10.125 ± 0.800 |
| resolved_front | 10-1-0 Set | 427 | 53.375 ± 2.410 |
| resolved_front | 4-4-3 Anchor Match | 35 | 4.375 ± 0.515 |
| resolved_front | 4-4-3 Hinge Carry | 39 | 4.875 ± 0.774 |
| resolved_front | 5-3-3 Over (no exchange) | 40 | 5.000 ± 0.612 |
| resolved_front | 5-3-3 Tilt Lock | 41 | 5.125 ± 0.921 |
| resolved_front | OPEN | 228 | 28.500 ± 2.354 |
| staging | cancelled | 4 | 0.500 ± 0.000 |
| staging | staged | 69 | 8.625 ± 1.161 |
| staging | stationary | 737 | 92.125 ± 2.593 |

### Zone pursuit

| Pursuit | Scheme | Snaps | Anchor share | Breaks | Seconds | Metres | Unclaimed / catches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| off | Grid | 97 | 73.0% | 79 | 4.334 ± 0.289 | 22.809 ± 1.490 | 4/7 |
| off | ZONE_DROP | 88 | 71.2% | 68 | 4.128 ± 0.206 | 21.990 ± 1.245 | 9/11 |
| on | Grid | 92 | 73.8% | 67 | 4.268 ± 0.320 | 20.541 ± 1.542 | 4/7 |
| on | ZONE_DROP | 87 | 76.0% | 74 | 3.507 ± 0.112 | 19.993 ± 1.019 | 8/11 |

## Measurement notes

Garvian Guardians are A and Ala Apex are B in seeds 1–4. The tables count executed call fields, including one substitution of FREE for a requested READ. Staging is the status at initiation. Of 69 staged releases, 23 were snap-40 READ, 35 ordinary READ and 11 JET. Each game's two sides are averaged before computing SE over the four seeds. The formation column pools mirrors under the right-strong key. The display column gives each attack-relative picture.

Of 810 paired calls, one logged an offence fallback, seed 4 restart 3/125, 45/54 Split READ, late motion. The play ended offside. The other three cancelled starts ended on the clock. Four play results in total recorded foul/offside (seed 1 restarts 3/123 and 5/248, seed 2 restart 2/78, seed 4 restart 3/125). Those results do not identify a player or an infraction phase. Alignment scene tests check legality separately.

[Sample driver](atlas50a/sample.py) uses [the RB-3.49e observer](atlas49e/zones.py). Controls remove only zone_pursuit. Arms use the same seeds but live trajectories and snap counts can differ. Grid pools Set Grid and OPEN BASE_ZONE. Breaks use the first attacking control beyond the shallowest anchor row, including a carrier crossing. Means ± SE use qualifying plays measured from snap release and the line respectively. Anchor share pools live defender milliseconds after the attacking carrier reaches the line with a position command within 1 cm of the assigned anchor. A catch within 10 m of any anchor is unclaimed if no defender's most recent intent targets that receiver. Each catch counts once. These observations describe commands at engine steps. Run `python3.13 -m audit.native.atlas50a.report` to verify compressed PC5 equality and reproduce [the tables](atlas50a/TABLES.md).

## Seed-1 references

The [soak identity file](soak/identities-k10.json) pins both configurations with workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`.

### FINAL4_K10_ATLAS_EB4 60 – 71

- trace_hash `d9e65e24ceb9949f3cda4078e630027053fa8d66b617c4bdd63a8a604d776f56`
- state_hash `ea99f0908cbef472c2d58b4b188da4713d73f9e63bf9bde982724ad820f63da0`
- config_digest `daf46df63bdc91640eb3a5ee7e31968c2319edb935ee4eb67e5bfd718f9f4735`

### FINAL4_K10_PC5 82 – 102

- trace_hash `508a0e5bfa34983099552c25c61d0f9d838ab5ebdb9e75f19c7aa7295d7e6bbd`
- state_hash `6bceafd9d70cb3386284b629a795cfa8aaa4524800a22cadf313babefa538e51`
- config_digest `5df937a82cb88b61be5aaa9f4423545789981343c94db9be6622ce830c3cbcc7`
