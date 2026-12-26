# OWNER BRIEFING

1. **Accomplished.** CX-H18 adds a two-body contact lab, records the reason a hold ends and follows the ball past a Keeper's first touch. The exact and normal-error maps include the failures.
2. **What works now.** Give the athletes their actions and clocks. The engine executes the approach, strike, hold, fall and spot. It distinguishes a legal stop from simply getting in the way. We can account for the 56 puzzling two-hand releases.
3. **Unproven.** The drill can prove contact possible but cannot certify every miss impossible. Eighteen exact starts remain unresolved. The ordinary approach missed 19 starts in which another command reached the man. The rating gate fails with normal error.
4. **Blocking.** Contact often happens too fast to count as a controlled arrival. Off-ball contact below the legal band after falls dominates the block results. The measured force data do not establish a dynamic grip limit.
5. **Recommended action.** Review arrival control and the continuation of hand actions during a fall before joining the skills in H19. Keep the current physical parameters.

## Evidence and status

Base [ef1c2bd65](https://github.com/drelenj/beastball_simulator/commit/ef1c2bd65) on claude/cxh17-final. Tested engine [ee6175a](https://github.com/drelenj/beastball_simulator/commit/ee6175a) on codex/cxh-18. The action harness and release attribution are **IMPLEMENTED** and **TESTED**. Complete reach certification remains open. No decision, pricing, belief, physical standard, ball, grip coefficient, voice, Python simulator or historical reference change.

| Check | Verdict | Measurement |
|---|---|---|
| Specified base before editing | PASS | [Linux and Windows, including exact](https://github.com/drelenj/beastball_simulator/actions/runs/51932239895) |
| Local Release | PASS | 20/20 CTest. Rulebook check, value check and scan of 331 sourced parameters passed |
| Five exact seeds, both platforms | PASS | [Hosted tests](https://github.com/drelenj/beastball_simulator/actions/runs/51937692293) |
| Every reachable miss explained | PARTIAL | 37 proven misses classified. Another 18 starts have no reach certificate |
| Grip releases | PASS on observed edges | 480 exact and 2,058 ordinary lab releases, every one labelled. Both live banks also checked |
| Ratings | FAIL | No exact binary reversals. Fourteen ordinary reversals. Several ratings never distinguish outcomes |
| Live outcomes | PASS | PL1 −0.69 percentage points. All other fresh counts unchanged |
| Walking pickups | PASS | 1,097/1,152 for the slow balls on both builds. Across all rolls 2,289/2,496 on both |
| CPU | PASS | 0.979× base fixture, 0.998× front fixture |

### Drill limitations first

The given task is a drive wrap, a straight run or named move, or protection of a spot or lane against one named answer. No menu, changed intent or target substitution. This is an actuator test with supplied body coordinates. Reaction, running steps, traction, actual segment geometry, strike error, grip and contact still apply. Normal error uses the motor streams, not a new strategic or visual decision. This tests the contact hardware in isolation from the problem of learning the carrier's path in live play.

One run through the map contains 1,007 starts, of which 431 are controls and 576 change one rating. Five exact repetitions check seed invariance. The archive keeps one copy and four normal repetitions. Counts are fixture cells, including intentional repeats. They do not estimate a match rate. In particular the straight comparison is replayed at every cue. The 269 non-block controls comprise 72 entry cells, two distant negative controls, 27 mass combinations by angle, and 168 paired move cells. Mass varies independently at 81.56, 99.70 and 121.96 kg. Field position starts at (20, 35) m, carrier speed 4 m/s. The tackler starts 8 m ahead, initial speed 1 or 5 m/s, offset −2, 0 or 2 m and bearing −45°, 0° or 45° relative to head-on. Cut cues are 300, 600 or 900 ms. Reported initial closing speed is the projected relative velocity. The drill ends at grounding, loss or 2.5 s. An off-ball attempt lasts at most 3 s.

A lower tackle count can include a runner falling without defensive credit. A block can deny the spot and still be illegal. The drill uses the carrying body's horizontal coordinates as the ball centre before each step. Spots are the adjudicator's ball coordinates at grounding, with no extra hand offset. Distances after contact are signed changes along the attack axis. The individual records distinguish ever having a one-hand hold, ever having two, total active time, and whether a tackle resulted. The two grip columns can overlap.

### Part 0. Existing skills

[Same feeds by form](feed.csv) · [first solid contact and palm geometry](palm.csv) · [clock shortfalls](shortfall.csv) · [release comparison](release_style.csv)

| Given action | Exact baseline | Main obstruction | Paired control |
|---|---:|---|---|
| Half volley | 6/90 | 54 hand edges, 18 body, 12 outside reach | Present the palms against the descending ball as the hands move. 18/90, or 30/90 with a step to the receiving line |
| In line over the shoulder | 29/138 | 84 body first, 18 outside reach, 7 too fast | Square hips only 15, also move feet 17. Offset only 29, open to the gaze limit 4, turn fully 6 |
| Catch then throw in one jump | 22/108 | 84 late loads, 2 short of range | Giving the touch technique instead makes 6 apex throws possible, but only 15/108 across the full grid |

* **Low feed.** At the 54 edge contacts neither palm faced the arrival. Thirty had one palm close enough, six had both and 18 had neither. Contact was 10–30 ms before the appointment. The ball is still falling here. The roll correction alone misses this geometry. The paired diagnostic uses relative hand speed for a descending aim within a two-hand window of the floor. Under normal error the same comparison is 37 to 53 of 360, and with the foot command 43 to 103. This is an isolated execution experiment. No change to catch odds or live wrists.
* **Over shoulder.** Of the 84 body contacts, 12 were on the head and 24 each on the upper trunk, lower trunk and hips. Neither palm was within the window at these impacts. The hip turn cut body hits to 42 but moved 66 trials outside reach. With error, the original held 65/552. Offset alone held 50. A turn without a feasible wrist path is insufficient. Human impossibility is unproven.
* **Air release.** The feed arrives around a quarter of the jump. The exposed-to-loaded transition and overhand release require about 444 ms combined. An earlier windup would use a ball still in flight. Median shortfall on the 84 late requests was 291 ms. Eighteen lacked time even by landing and 66 had theoretical clock room for a different slot. That is a necessary timing check, not 66 additional makes. The original 25% and 50% releases all failed, 22/36 at 85% hit the spot. Normal error gave 28/432 on spot overhand and 15/432 touch. The commands and deadlines were kept separate.

### Keeper

[Breakdown](keeper.csv) · [individual attempts](saves.csv.gz)

The incident ball must cross inside the mouth without the Keeper. After the first attempt we propagate the deflection, including bounce and roll, to the plane or rest. A prior crossing stands. A saved palm contact without possession is a parry. Other saves are solid contacts including hand edges. No second effort, rebound shooter or invented credit for touching a goal.

| Exact command | On frame | Held | Parried | Other kept out | All saves | Goals |
|---|---:|---:|---:|---:|---:|---:|
| Stand | 648 | 20 | 16 | 0 | 36 | 612 |
| Dip | 648 | 40 | 20 | 78 | 138 | 510 |
| Step | 648 | 192 | 12 | 54 | 258 | 390 |
| Low dive | 648 | 0 | 68 | 18 | 86 | 562 |
| High dive | 648 | 96 | 102 | 36 | 234 | 414 |
| All exact | 3,240 | 348 | 218 | 186 | 752 | 2,488 |
| All normal | 12,960 | 346 | 467 | 577 | 1,390 | 11,570 |

Of 825 ordinary palm contacts, 12 still went in. The five-command grid differs from the older Keeper radius drill. Locally the latter differed from the pinned file by one hand versus body attribution at 2 m radius, 20 m distance, 0.4 and 23.5 m/s. The same local difference was present before unifying ground speed. Saves stayed 412 in that cell. The hosted reference remains intact.

### Parts 1 and 2. Arrival, contact and control

[Full map](contact.csv.gz) · [reach evidence](reach.csv) · [all misses](misses.csv) · [second search](outer.csv) · [angle, closing and timing](entry.csv) · [mass pairs](mass.csv) · [stages and spots](stages.csv)

The reference command shares the live approach and lateral step functions. We replay the same carrier first. An actual capsule contact proves that a contact was possible. On each exact miss we try 69 alternate commands through the same motor, ranging from straight extrapolation and braking to turn-first and a lateral plant. The residual search adds up to 912 commands covering plant angle, timing and approach pace. These are existence witnesses, never inputs to the acting athlete. The 60 m negative controls cannot close even at both top speeds for the whole trial plus both standing reaches and a full step. The supplementary bound gives away all traction in each of 24 projected directions and permits a free choice of one plant. A negative gap there proves nothing about feasibility.

| Exact non-block trials including rating sweeps | Cases | Touched in main run | Credited tackles |
|---|---:|---:|---:|
| Main motor witnesses | 518 | 518 | 500 |
| Alternate motor witnesses | 19 | 0 | 0 |
| Outside optimistic reach | 2 | 0 | 0 |
| Search inconclusive | 18 | 0 | 0 |
| Total | 557 | 518 | 500 |

* **19 approach failures.** Fifteen stayed wide. Nine of these are repeats across the mass matrix, four respond to a timed lateral plant and two mirrored cuts to a different entry bearing plus a plant. Four came within horizontal range without achieving the strike geometry. Trials 9 and 49 were found only in the extra search, at 1,490 and 1,481 ms. The main archive retains the initial oracle column. The reduced tables merge the two extra witnesses. The unproven 18 include 17 wide and one geometry miss.
* **18 failures after touching.** Six grips ended when the holder grounded. Eleven groundings had no tackle credit under the contact rule. In the other case, 561, the hurdler was touched at 913 ms, closing at 8.47 m/s, without a wrap. No miss is relabelled as a tackle.
* The normal map inherits the exact feasibility label for each start. With error, 2,057/2,228 touched and 1,916 tackles were credited. Failures were 171 no contact, 82 overload, 32 uncredited down, 14 grounded holder, 10 standing holds at the limit, two loose balls and one no wrap.

Arrival is stricter than touch. Before contact, the torso must face the target, the arm must span the surface gap and height difference, the capture point must be supported and the positive relative closing speed must be stoppable over the surface gap plus a recovery step. This last diagnostic asks the tackler to absorb even the carrier's part of closing speed. It is conservative for collisions. It is a diagnostic, never a contact veto. On the 269 exact controls only three trials had both controlled arrival and a touch, two with tackle credit. Four entered that envelope then missed. Median relative closing at first touch was 8.58 m/s. At first touch the required deceleration exceeded 7.05 m/s² on 227 of 230 contacts.

| Control | n | Controlled | Touched | Ever one | Ever two | Any hold | Down | Credited | Touch to down, median ms | Median gain m | Median spot x, y m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Straight, exact | 75 | 0 | 60 | 17 | 43 | 60 | 60 | 60 | 448 | 1.19 | 26.08, 34.90 |
| Cut, exact | 82 | 7 | 58 | 14 | 48 | 58 | 53 | 53 | 448 | 0.77 | 25.54, 35.24 |
| Straight, normal | 300 | 19 | 229 | 217 | 58 | 229 | 227 | 227 | 448 | 1.16 | 26.05, 35.19 |
| Cut, normal | 328 | 39 | 230 | 215 | 65 | 230 | 208 | 208 | 448 | 0.82 | 25.76, 35.39 |

[Paired braking control](response.csv.gz) uses policy 0 for the main motor and 36 for an alternate command absorbing the carrier's relative speed earlier. Across the 269 controls, controlled arrivals changed from 7 to 10, contacts from 230 to 231 and tackles from 219 to 224. With error over 1,076 controls, arrivals went from 58 to 41, contacts from 906 to 867 and tackles from 859 to 836. No substitution in live play.

### Grip diagnosis

[Local releases, original bank](grips_lead.csv) · [capacities and loads](reasons_lead.csv) · [hosted repeats and fresh starts](grips_hosted.csv) · [lab releases](releases.csv.gz)

| Active grip ended | One hand | Two hands |
|---|---:|---:|
| Overload for 95 ms | 138 | 3 |
| Holder grounded, hands no longer wrapping | 33 | 52 |
| Technique changed | 6 | 3 |
| Hands withdrawn | 1 | 1 |
| All | 178 | 59 |

These 237 releases reproduce locally on the 102000000 and 102100000 banks with the observation patch at 16245e9. The 56 non-overload two-hand releases split 52/3/1. The 52 had a median last applied load of 51.4 N and all had fallen. A release records why the link disappeared, including releases during a stop. It is not equivalent to an escaped runner. These banks are separate from the 672 fresh starts. The hosted compiler gave 236 releases on these older seeds before arithmetic consolidation. No reason was inferred from a zero overload timer. The code records the edge as it happens in Hold::release. A new acquisition resets the record.

**Human comparison.** [Escobar-Molina et al., 2023, Table 2 and protocol](https://doi.org/10.3389/fspor.2023.1190369) measured seated isometric pulling using the uniform grip. These are 29 male grapplers. The assay includes shoulder and back effort. It is not a moving torso wrap or a 95 ms tear test.

| Grip | CX at 100.4 kg, Strength and Tackling 0.7, N | Study mean force ± SD, N | Study peak, N |
|---|---:|---:|---:|
| One hand, torso | 287 | Right 378.5 ± 106.1, left 393.7 ± 91.1 | 443.9, 454.7 |
| Two arms, torso | 717 | 720.5 ± 201.7 | 826.2 |
| One / two hands, fabric | 143 / 287 | Same uniform assay above | Same assay |

CX applies 11.6 N/kg times mass, Strength, Tackling efficiency and grip quality, then halves one-hand force. Torso quality is 0.8 or 1, fabric 0.4. Both torso numbers lie within one study SD of the corresponding mean. Cloth is substantially lower. No grip change.

### Part 3. Named answers

[Cue grid with speed, support and security](answers.csv) · [paired state at contact](response.csv.gz) · [load and escapes](force.csv)

Four starts per cue and technique, with the same drive wrap, handed mirror, approach and error stream as continuing straight. The 0 to 1,200 ms cues are spaced 200 ms apart. At 0 the median lead over straight contact is 936 ms, at 800 it is 136 ms. The last two cues generally occur after impact. A clean escape means past the defender with the ball, upright, without having been held. A missed credit does not automatically win.

| Carrier command | Exact clear / 28 | Normal clear / 112 | Exact tackles / 28 | Normal tackles / 112 | Timing finding |
|---|---:|---:|---:|---:|---|
| Straight | 0 | 0 | 28 | 112 | Paired reference |
| Cut | 6 | 24 | 22 | 85 | Two of four exact escapes at each of 0, 200 and 400 ms. None later |
| Spin | 0 | 1 | 28 | 111 | One normal escape at 0. Still spinning on the 800 ms contact |
| Stiff arm | 0 | 0 | 28 | 112 | No clean window. Traction limits the push |
| Hurdle | 0 | 0 | 22 | 89 | Airborne on all four exact contacts at each of 400, 600 and 800. Six uncredited groundings |
| Run through | 0 | 0 | 28 | 112 | Truck state still active at contact at 800, exhausted by contact at 400 |

No move dominates. At first contact after the 400 ms command, the exact hurdler was a median 0.60 m up. The hurdle command flag itself ends at takeoff. Use the airborne column in the paired state table for that move. The support column measures the minimum remaining capture-step distance in metres. Negative is outside support. Speed differences use the paired straight exit, so different stopping times matter. All these commands entered exposed. The security test was 172.6 N on the ordinary 0.7 contact grid. No ball came loose there. The wider rating bank had two losses with error.

The first stiff-arm fixture extended the carrying arm too. That was a drill fault. [Before](arm.csv) all six exact hand-contact milliseconds in the sweep were on the wrong side. [After](free.csv) all six were eligible and all six capped. Requested impulse rose from 0.810 to 1.012 N·s across ratings, but available impulse remained 0.743 N·s. With normal error 24 of 24 eligible milliseconds were capped. The probe changes neither traction nor force.

### Part 4. Blocking

[All mass and entry cells](blocks.csv) · [objectives](objectives.csv) · [first violations](fouls.csv)

Blocker starts stationary. The rusher starts 3 m away at 4 m/s, from −45°, 0° or 45°. The protected point is 3 m behind the blocker. A spot is breached within one torso radius. The lane is breached on crossing its line within half an arm span to either side. The around path clears the end of the arms. Push and rip use the existing hand motor. Rulebook §8 restricts off-ball contact to the allowed body band and disallows holding in a block. The lab records the existing minor and major verdicts without softening contact. Head adjudication is unchanged and excluded from this analysis.

| Exact trials, 27 each | Legal denials | Breaches | Blocker violations | Longest engagement median ms | Maximum displacement median m |
|---|---:|---:|---:|---:|---:|
| Lane, around | 8 | 5 | 18 | 11 | 1.41 |
| Lane, push | 2 | 4 | 24 | 2 | 1.27 |
| Lane, shed | 2 | 4 | 24 | 2 | 1.27 |
| Spot, around | 11 | 1 | 16 | 6 | 1.37 |
| Spot, push | 0 | 3 | 25 | 3 | 1.51 |
| Spot, shed | 0 | 3 | 25 | 3 | 1.51 |

A legal denial here requires no breach and no blocker violation. A breach and a foul may coexist. Of 162 exact trials, 132 had a violation. First sites were shin 113, foot 18, thigh 1. All occurred at or after a fall began, as did all 508 of 648 with error. Six exact trials had the rusher as the first offender. The active hand-engagement timer stops as soon as the hand disengages, even when the bodies still obstruct each other. The very short engagements and collisions during falls are why this is not proof of sustained legal blocking.

### Ratings and regression

[Six values per rating, actor and error mode](sweeps.csv) · [each reversal](reversals.csv)

One tenth at a time from 0.5 through 1.0, other ratings 0.7. The same stream is reused across each sweep. Actor 0 tackles or blocks. Actor 1 carries or rushes. The success columns use credited tackle, clean escape, legal denial and lawful penetration respectively. Changed traces count matched groups in which at least one recorded field changes. These are binary reversals at the same start and draw, not a fit of a team success rate. An unchanged score can hide a real motor effect.

| Rating | Observation in this map |
|---|---|
| Tackling | Changes both exact entry groups. Eight normal trials per level all ended tackled. Technique changes can be masked by successful contact |
| Takedown, Evasion | No trace change. They own comparisons in menu.cpp, which this test bypasses |
| Strength, Balance, Speed | Changed physical traces. No binary reversal in this bank. Strength effects were often limited by traction |
| Agility | Normal tackler wins 3, 6, 6, 8, 7, 7 of 8. Two matched losses at higher levels, both holder grounded |
| Deceleration | Normal tackler wins 7, 6, 6, 7, 7, 7 of 8. One matched loss from grounding |
| StiffArm | Changes requested force only on this grid. Every eligible effort saturated |
| Truck, Spin, Juke, Hurdle | All changed some physical traces. None produced a clean escape on the small rating sweeps. The wider cue grid is separate |
| Blocking | Normal legal denials 13, 15, 12, 13, 9, 8 of 48. Eleven losses at adjacent ratings, all due to illegal contact. The rusher's around command does not use Blocking |

**Live paired checks.** [Base](https://github.com/drelenj/beastball_simulator/actions/runs/51932388000) · [H18](https://github.com/drelenj/beastball_simulator/actions/runs/51937692196) · [counts and changed rows](regression.csv) · [pickup bank](pickup.csv) · [paired CPU seconds](cost.csv)

| Same fresh starts | n | H17 final | H18 | Change in percentage points |
|---|---:|---:|---:|---:|
| Standing intended catch | 960 | 915 | 915 | 0 |
| PL1 intended catch | 144 | 132 | 131 | −0.69 |
| PL2 intended catch | 288 | 231 | 231 | 0 |
| Jogging cards intended catch | 240 | 225 | 225 | 0 |
| TL1 tackle | 672 | 292 | 292 | 0 |
| TL2S tackle | 336 | 207 | 207 | 0 |
| T2 tackle | 360 | 334 | 334 | 0 |
| Solo goal | 400 | 400 | 400 | 0 |

* The arithmetic is now the same ordered square root for the grounded motor, speed used in stride and remaining drive. Previously the last two used platform hypot implementations. The given actuator uses the engine bearing rather than the system arctangent. No equation coefficient changed. The first cross-platform comparison on the earlier map showed differences in 14 exact rows. A local link-time substitution of square root for hypot reproduced the new exact digest. The final five contact digests all equal `3897a725b783eaf6f3e774b584b5d6950b225a40fa4b8d6fb84d5e1d6a2b7c2a`. The original failed check remains visible in [the earlier run](https://github.com/drelenj/beastball_simulator/actions/runs/51934506639).
* There is numerical drift in normal play. [PL1 seed 180900054](diff_pl1.csv) changed from target to loose after consolidating speed arithmetic. The earlier [observation build](https://github.com/drelenj/beastball_simulator/actions/runs/51936507043) matched all fresh outcome counts. Individual fields are provided for [jog](diff_jog.csv), [PL2](diff_duo.csv), [TL1](diff_tl.csv), [two on one](diff_pair.csv) and [T2](diff_t2.csv). On the two older hosted banks PL2 stayed 236/288 with two opposite changes and TL1 stayed 301/672. Local original-bank TL1 gave 302/672 in the attribution run. Use within-environment comparisons.
* Three interleaved CPU trials per fixture, 12 simulated seconds and 924 decisions per trial. Median base fixture 4.396 to 4.303 CPU seconds, front 9.943 to 9.926. Compared decision files are identical. This is a matched workload, not a production match projection.
* No previous Keeper result was repinned. [The test workflow](../../../../.github/workflows/cxh.yml) runs both platforms, checks the frozen human references and compares exact digests. The Linux and Windows CTests passed 20/20 on each platform. Comparing the parsed files from both hosted jobs with the local build also found zero differing rows in all 5,035 contact records, 2,538 grip releases and 16,200 Keeper attempts, including normal error. The five-seed comparisons include contact outcomes, clocks and selected continuous measurements at the lab's output precision. They do not assert bit identity of every live state.

### Reproduction

Use a Release build, from the repository root. No external data is needed for the local maps. The script for supplementary commands builds private copies in a temporary directory. It does not patch the working engine.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build -C Release --output-on-failure
sh audit/native/cx/h18/probe.sh build
sh audit/native/cx/h18/feed.sh build
sh audit/native/cx/h18/approach.sh build
python3 engine/tests/human/h18_report.py build
```

The optional second argument to the reducer is a parent directory for the paired jobs. Unzip samples from the linked workflows with their base and front directories intact. The job inputs and split are in [h16b.sh](../../../../engine/tests/human/h16b.sh). Put the original local attribution runs under local/tl/102000000 and local/tl/102100000, using the same environment as tasks 10 and 11 with cx_decide at 16245e9. For each executable old and new, run cx_minute with section13.txt, epv-v2.txt, OUTPUT, fixture base or front, and 6. Name OUTPUT old-base-1.csv through new-front-3.csv. With no optional argument the checked-in paired evidence is preserved.

Raw files use exact=1 for error off, milliseconds for clocks and SI units elsewhere. A missing instant is −1. Unobserved contact measurements default to zero, so filter by touch_ms before taking a contact median. For held trials use held_ms > 0. Read the held spot as an official grounding spot only when credited. In the answer table active_at_touch is the move timer. Consult [response.csv.gz](response.csv.gz) for actual airborne time at impact. The side offset in the clearance feed is in half-arm increments.

## Proposals for the lead

1. Separate ending a hold because the tackler grounded from escaping a grip by force in future tackle calibration. Preserve the measured release condition. Test a velocity-matching entry with enough room to finish the hand set against oblique cuts, especially the unresolved starts.
2. Test stopping the push when a blocker or rusher begins falling. Keep passive collision and every rule witness. The present data cannot decide whether the actor initiated a new low strike or was still moving through the fall.
3. Measure one- and two-hand slips on the match jersey at controlled loading rates and compare with dynamic body wraps at equal mass. The study's mean unilateral to bilateral ratio is about 0.54, against 0.50 for the same cloth quality in CX. Test a separate fabric calibration only after that measurement. Neither seated force nor the 56 unexplained releases justifies a stronger grip today.
4. Retest descending wrist presentation across the full air and rolling maps before adopting it. For overhead passes, separate body clearance from the instant the hands must already face the ball. An appointment that predates control should be returned as such to the next action in the chain.
