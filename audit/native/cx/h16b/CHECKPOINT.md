# OWNER BRIEFING

1. **Accomplished.** CX-H16B adds a running stoop and an isolated execution lab. It runs the same prescribed actions with execution error off and on. The original one-second pickup drill penalised braking and sometimes put a receding ball behind the runner. Both that control and a separate motor-scheduled test are here.
2. **What works now.** With error off the runner stayed on his feet and secured all 444 scheduled stationary and 2 m/s tests, covering every tested rating. The throw solver missed by at most 0.018 mm on the 143 power-sweep launches it solved.
3. **Unproven.** The bend times and use of two maximum joint angles together are hypotheses. The maps measure a prescribed action to first contact or failure. They do not establish real-world probabilities, reliable handling under pressure, or a successful next action.
4. **Blocking.** With normal error the same slow pickups went 2,229/3,552. PL2 and jogging cards miss the regression limits. There are two exact rating reversals in the scheduled test, four in the appointment control, and 35 bracketed failures on the catch map. All 35 have body contact first.
5. **Recommendation.** Keep the lab and review the descending hand path, the low ball sighting and the faster crossing pickups before relying on the stoop in free play. No outcome tuning or change to a previous physical standard.

## Evidence and scope

**IMPLEMENTED** on `codex/cxh-16b`, from `claude/cxh16-final` at `4ec255552`. The lab, C++ execution code and checks are at [59ad41ea6](https://github.com/drelenj/beastball_simulator/commit/59ad41ea65af4622689cf0690f08ee5ffce933c6). Free-play results use the same engine at `1f9ae9ac5`. The subsequent change only adds a lab schedule, test registration and CI comparison. The Python simulator and its references are unchanged. The new Python file is an offline CSV report for C++ trials.

**TESTED** means the named experiment was run. A green test harness does not make a missed sport gate pass. Acceptance belongs to DreLen.

| Check | Evidence | Result |
|---|---|---|
| Lead build first | [Initial run](https://github.com/drelenj/beastball_simulator/actions/runs/51882943732) failed the inherited literal scan. Replaced a units divisor with the equivalent clock ratio and documented the solver iteration count in the scan. [Both platforms](https://github.com/drelenj/beastball_simulator/actions/runs/51883359155) then passed. | PASS after scan repair |
| Exact action, 5 seeds | [Execution CI](https://github.com/drelenj/beastball_simulator/actions/runs/51886827826), [original map run](https://github.com/drelenj/beastball_simulator/actions/runs/51886170630), [main digest](exact.txt), [scheduled digest](pickup.txt) | PASS 16/16 on Linux and Windows, both digests identical |
| Hidden possession, carrying and landing | Head-only twins give identical memories. Exposed upper body supplies possession. Delivered ground observation cancels the hold. Play twins also change the hidden holder, pose and landing together. | PASS |
| Off without the new reach | Same compiler control suppressing just the new reach candidate, recorded CSVs on 264 starts, and both CPU choice logs | PASS on sample |
| Slow balls on feet | 444/444 exact scheduled, 370/444 exact at fixed time, 2,229/3,552 normal scheduled | PASS scheduled exact, FAIL control and normal |
| Map interiors | [35 failed brackets](holes.csv), 35 body contacts | Explained at first contact, unresolved placement |
| Higher rating never worse | [6 exact and 169 normal paired reversals](inversions.csv) | FAIL strict per-trial check |
| Free play | [Paired trials](regression.csv), [loose events](loose.csv) | FAIL PL2 and jogging |
| CPU | [Three interleaved pairs](cost.csv), median CPU ratios 1.013 and 1.012 | PASS |

### Contract

`engine/tests/decision/abilities.cpp` fixes the actor, action, target and decision time. There is no policy search or replacement action. The same actor has the standard test body, height and span 1.8772 m, standing reach 2.3746 m. All other ratings stay at 0.7. The usual delivery, reaction, hand-set, palm-speed, adjustment-window, traction and collision constraints apply. Free decisions are reserved for the regression runs.

The lab's scoped `Execution` guard sets a thread-local switch and restores it. No match setting turns it on. Exact mode removes motor and optical errors, fixes phase choice, centres deflections and swats, gives a secure at probability ≥ 0.5, and resolves grip by the largest grip score, first in stable order on ties. Voice still has a physical range. Gaussian drift, quality and hand-action errors use the same zero-noise path. The given-action tests bypass decisions and communication entirely. They do not exercise all these streams in a game.

Each of 5,322 main and 948 additional prescribed settings runs on five exact seeds and eight normal repetitions. Within each build the exact check compares all printed fields to 17 significant digits apart from seed. Across builds the digest compares the ordered result, posture and event millisecond. Random streams are paired within each one-rating sweep. Repeated control geometries across sweeps are intentional, so the counts are coverage counts, not independent match observations.

Both CI artifact sets were compared with the local map. All 56,430 outcomes agree. The largest difference in an exact miss or palm gap was below 4 × 10⁻¹⁵ m. In normal scheduled pickups some numerical paths differ. Relative to the local run the largest palm-gap differences were 6.96 mm on Linux CI and 9.68 mm on Windows. This is not byte parity of the normal maps.

### Body and motion

The knee flexes, hip descends and torso rotates forward about it. The shoulder, head, articulated limbs, eye, hand anchors and mass centre follow. The contact rig and occlusion scene use those parts. Arm contact includes shoulder velocity. Forward mass displacement enters the existing balance test. Gaze follows the pickup while descending. Shortening the projected leg by cos(half knee flexion) reduces the stride ceiling. Deceleration remains bounded, so entry momentum persists. A one-ulp negative drive initially masked the required braking. The motor now asks for the actual excess over that ceiling while bent.

The default descent takes 0.40 s, ascent 0.50 s. At full flexion shoulder height is 0.665 m, eye 0.804 m, mass centre 0.469 m and projected speed limit 3.067 m/s before the set cost. With a 0.723 m arm there is 0.157 m of vertical reserve to the centre of a grounded ball. The straight neck and two equal leg links are approximations. The reach planner checks height, forward lean, stride loss, remaining descent and hand travel, and offers a separate stoop with its rise time through the existing form comparison. No adjustment to catch odds, pass value, voice, grip or the ball.

[Soucie et al., Haemophilia 2011, CDC joint ROM tables](https://archive.cdc.gov/www_cdc_gov/ncbddd/jointrom/index.html) give adult men 20–44 passive maxima averaging 137.7° knee and 130.4° hip flexion. These are separate passive measurements. No applicable running pickup data established the coupled angles, trunk rate, stride cost or times. [81 sensitivity cases](bend.csv) cover knee 100/120/137.7°, hip 110/120/130.4°, descent 0.30/0.40/0.60 s and rise 0.35/0.50/0.75 s. Trunk lean is hip minus half knee, 61.55° in the default, averaging 153.875°/s down. At 100/110° the hand falls short vertically by 0.138 m. This is a pose and recovery sensitivity test, not 81 refits or live trials.

## Prescribed actions

![Exact and normal action maps at .7](maps.svg)


[Main map](maps.csv.gz) and [scheduled pickup map](pickup.csv.gz) contain the individual outcomes. [Actions](actions.csv) breaks them down by movement, bounce leg and phase. [Ratings](ratings.csv) and [slow balls](slow.csv) report the number attempted, successes, error and failure counts. Each row records the technique, final posture, closest two-palm gap or target miss, relative speed at hand contact or launch speed, secure probability, elapsed seconds and exit speed. A zero speed or probability in a non-contact failure is a placeholder. No shot was launched for `no_solution`. Miss distance averages exclude that case.

At 0.7, sweeping Catching for the receive maps and Throw Power for throws, these are separate actions on deliberately difficult grids. They include infeasible heights, offsets and speeds.

| Given action | Exact successes | Normal successes |
|---|---:|---:|
| Upright catch | 33/240 | 95/1,920 |
| Low catch | 14/120 | 28/960 |
| Off a bounce, upright | 0/54 | 0/432 |
| Off a bounce, stoop | 48/54 | 219/432 |
| Fixed-time pickup, stoop | 22/31 | 90/248 |
| Fixed-time pickup, lunge | 0/31 | 0/248 |
| Fixed-time pickup, dive | 20/31 | 117/248 |
| Motor-scheduled pickup, stoop | 30/31 | 137/248 |
| Full overhand, within one ball radius | 22/32 | 6/256 |

- **Catch.** Six ball centre heights from 0.10 m to standing reach, five offsets across the arm envelope and 5/15/25/35 m/s horizontal speeds. The ball descends at the appointment. The athlete stands facing the pass or runs at half top speed across or away. The low and upright actions are assigned in the fixture before execution. The tests keep the footfall line prescribed. There is no last-second dive to inflate the result.
- **Pickup.** Gait codes −1/0/1/2 mean standing at rest, half the walk–run transition speed, half top speed, and full entry speed. The same ball is presented to the three independent actions at rest and rolling at 2/4/6 m/s toward, across and away. In the one-second control, a man at full speed must lose speed when low and can run out of time. A pure lunge extends horizontally and never lowers the shoulder enough here. At 0.7, 22 lunge trials ran out of reach and nine hit the body.
- **Scheduled pickup.** The order is still given at zero. The motor budgets closing distance lost to bending, hand set and braking and advances the moving target until intercept. The start is unchanged except on receding rolls which the fixed rail placed behind the hands. Those start ahead. Some fast rolls can stop before collection. `paced` in the phase column identifies this separate test. It is a laboratory scheduling control, not a new live decision rule. The 444 slow cases include repeated geometries from independent rating sweeps. In normal mode the 1,323 failures were 898 hand-edge, 327 body and 98 outside reach.
- **Bounce.** A 1.7 m launch with vertical velocity −4 m/s and horizontal speeds 6, 12 and 18 m/s uses the stepped impact and roll law. Appointments are at 20%, 50% and 80% of the first or second post-impact flight. The two running cases here change gaze with the same incoming azimuth. They do not sample three independent bounce directions. The first-bounce and second-bounce maps compare a given upright reach with a given stoop. At 0.7 upright, 36 miss reach, 10 strike the body and 8 lack set time. The low action loses five to body and one to hand edge.
- **Throw.** [Breakdown](throws.csv). Full overhand at rest or at half top speed, fixed target or target moving transversely at 4 m/s, height 1.4 m, downfield planes every 5 m from 5 through 40. Here the raw `speed` column denotes plane distance and `side` target velocity. The lab inverse solver iterates launch and time with the material law, then runs the windup, release and flight to the plane or floor. The normal-error miss is measured against the moving target at actual arrival. One radius is a reporting bin, not a completion standard. The solver returned 143 solutions in 192 power trials. The other 49 failed the elevation, time or convergence check. No proof of impossibility is claimed.

### Edges and reversals

A failure bracketed by successes on the same axis gets a row even when another axis also brackets it. The 35 exact flags were six central low catches from the front, four low and 15 upright lateral cases while running away, and ten speed brackets while running away. In all 35 the incoming ball hit the body rig before entering the two-hand window. At height 0.552 m and speed 5 m/s from the front, for example, the central ball contacts the body at 969 ms with 0.207 m palm gap while both ±0.361 m neighbours secure. A ball coming through the back has a different obstruction from one passing either flank. These explain the immediate obstruction. Whether a different arm path could avoid each one remains open. There are no bracketed exact failures on either pickup map, bounce speed or throw distance under this check.

`outside_reach` means the measured hands did not enter the radius by the end of the 100 ms grace period. It is not an oracle proof. `body` and `hand_edge` mean a solid contact won. `palm_side` means no legal window despite proximity. `too_fast` is an unsuccessful hand contact below half capacity probability, `capacity_draw` a failed normal draw at or above half. `not_sighted` and `too_late` distinguish observation and set time. On throws `floor` precedes the plane and `miss` is off centre by over one radius.

All six exact regressions are in the pickup timing and placement layer.

| Fixture and motion | Rating change | Error before → after, m | Lost to |
|---|---|---:|---|
| One second, half run, away 6 | Speed .6 → .7 | .168 → .213 | hand edge |
| Same | Speed .8 → .9 | .166 → .199 | hand edge |
| One second, full run, stationary | Deceleration .7 → .8 | .167 → .226 | reach |
| One second, full run, across 2 | Deceleration .5 → .6 | .166 → .174 | reach |
| Scheduled full run, across 4 | Deceleration .9 → 1 | .167 → .216 | hand edge |
| Scheduled full run, across 6 | Deceleration .8 → .9 | .166 → .212 | hand edge |

Stronger braking changes where the hands meet a crossing ball. The motor uses available braking rather than retaining the weaker trajectory as a fallback. Entry speed itself changes in a Speed sweep at a fraction of top speed. The 169 normal reversals are paired on the same random streams, so a falling count is not dismissed as a change of seeds. A smaller random displacement can remove a favourable misplacement. These data do not establish population monotonicity.

## Ratings and scale

The order in each row is .5, .6, .7, .8, .9, 1.0. Only the named rating varies. The vectors below count normal-error successes at each rating. Compare within rows because cells for auxiliary ratings are a smaller set of shoulder and crossing probes, with their own paired streams.

| Action | Rating | Successes in rating order | Attempts per rating |
|---|---|---|---:|
| Catch, all heights | Catching | 110, 117, 123, 142, 155, 172 | 2,880 |
| Bounces, stoop | Catching | 181, 206, 219, 242, 254, 255 | 432 |
| Scheduled pickup | Catching | 125, 131, 137, 139, 144, 150 | 248 |
| Scheduled pickup | Speed | 129, 130, 137, 137, 145, 144 | 248 |
| Scheduled pickup | Clarity | 40, 41, 43, 47, 56, 62 | 96 |
| Scheduled pickup | Vision | 36, 37, 36, 35, 36, 36 | 96 |
| Scheduled pickup | Reaction | 37, 36, 37, 36, 36, 36 | 96 |
| Scheduled pickup | Reflex | 36, 37, 38, 37, 34, 32 | 96 |
| Scheduled pickup | Acceleration | 36, 36, 36, 36, 36, 36 | 96 |
| Scheduled pickup | Deceleration | 36, 37, 32, 32, 34, 32 | 96 |
| Scheduled pickup | Agility | 40, 40, 38, 40, 40, 39 | 96 |
| Scheduled pickup | Balance | 43, 44, 44, 43, 42, 42 | 96 |
| Dive pickup | Jump | 74, 86, 111, 117, 115, 115 | 248 |
| Throw | Throw Power | 4, 5, 6, 8, 6, 6 | 256 |
| Throw | Throw Accuracy | 10, 13, 15, 20, 30, 45 | 256 |
| Throw | Touch | 11, 11, 13, 12, 12, 14 | 256 |

The runner starts in stride, so the null Acceleration result does not test acceleration from rest. Vision sets cone width. A centred target does not probe that boundary. Clarity changes spatial and velocity noise. Reaction and Reflex affect set and correction time. A later noisy sample can move a correctly prearranged intercept off target. With errors off there is no difference in the shoulder probe for any of the eight auxiliary ratings. The exact test is insensitive to Catching on the slow rolls and Jump on the chosen dive lines. The bounce panel isolates Catching, not all cross-effects of timing, perception and gait on a bouncing target. These maps do not isolate every rating combination.

Exact Throw Power solutions by rating are 11, 17, 22, 29, 32 and 32 of 32. Maximum solved downfield plane in metres, censored at 40, is 15, 20, 25, 35, 40, 40 standing to fixed and 10, 20, 25, 35, 40, 40 standing to moving. Running gives 15, 25, 30, 40, 40, 40 fixed and 15, 20, 30, 35, 40, 40 moving. Throw Accuracy and Touch leave solved exact throws perfect. The 0.1 m normal hit bin is much narrower than the error law at most ranges.

### Error sizes, metres

[Errors](errors.csv) uses the current standards. The four throw columns give one-axis SD at full effort standing, distance times tangent of angular SD. They describe the launch command even outside the range envelope. Touch contributes separate launch-speed SD, from 5% at .5 to 1% at 1.0. Palm SD is per component. The last two columns are fixation errors at 10 m, transverse and depth, before filtering. The source CSV includes cone widths and centreline results at all four distances.

| Rating | 10 m | 20 m | 30 m | 40 m | Palm | Fixed transverse | Fixed depth |
|---|---:|---:|---:|---:|---:|---:|---:|
| .5 | .367 | .733 | 1.100 | 1.467 | .040 | .065 | .149 |
| .6 | .314 | .629 | .943 | 1.257 | .034 | .056 | .129 |
| .7 | .262 | .524 | .786 | 1.047 | .028 | .048 | .109 |
| .8 | .209 | .419 | .628 | .838 | .022 | .039 | .089 |
| .9 | .157 | .314 | .471 | .628 | .016 | .030 | .069 |
| 1 | .105 | .209 | .314 | .419 | .010 | .022 | .050 |

## Free decisions

Paired start IDs from 150000000 plus shard × 100000. [Base bank](https://github.com/drelenj/beastball_simulator/actions/runs/51883027579) and [H16B bank](https://github.com/drelenj/beastball_simulator/actions/runs/51886170685). Each card bank has twelve 24-start shards. PL3 counts first intended catches per start with play continuing. Other pass drills count target endings. Tackle rows count tackle endings and solo counts goals. All differences below are percentage points, H16B minus H16 lead.

| Test | Starts | H16 lead | H16B | Change | Gate |
|---|---:|---:|---:|---:|---|
| Standing | 960 | 937 | 923 | −1.46 | PASS |
| PL1 | 72 | 64 | 64 | 0 | PASS |
| PL2 | 144 | 118 | 113 | −3.47 | FAIL |
| Jogging cards | 288 | 266 | 244 | −7.64 | FAIL |
| Real cards | 288 | 138 | 139 | +0.35 | report |
| TL1 | 336 | 166 | 168 | +0.60 | PASS |
| TL2S | 336 | 220 | 214 | −1.79 | PASS |
| T2 | 360 | 323 | 327 | +1.11 | PASS |
| Solo | 400 | 400 | 400 | 0 | PASS |

The old review reported 42/113 unrecovered. On these starts 49/136 lead and 63/138 H16B loose episodes ended without pickup. H16B ended 35 on clock and 28 on a boundary. Restricting to grounded passes gives 34/95 and 40/96. Of those 96, the attacking team recovered 49 and defence 7. No switch in the rules or strategy was used to compensate.

[Control digests](off.csv) cover every retained CSV on jogging shards 0 and 2, all of PL2 and PL1. The same compiler with the stoop candidate suppressed matched the lead byte for byte, 24 files. This isolates access to the form on that sample. It does not separate its motor cost from the effect of adding a candidate to a noisy choice. With the stoop available the [Keeper table](keeper.csv) changed in [22 of 60 cells](keeper_delta.csv). Across 33,040 attempts, hand-first went from 9,251 to 9,153, body-first from 7,238 to 7,293, saves from 13,670 to 13,835. The old reference is retained at its original path.

CPU measurements use `cx_minute` with 6 repetitions, 12 simulated seconds and 924 decisions per measurement. Median process seconds changed from 4.115 to 4.168 on base and 9.805 to 9.924 on front. All six paired choice logs were byte-identical. These are fixture costs, not whole-match projections.

## Reproduction

From the repository root in a Release build, run the following commands.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
python3 engine/tests/human/h16b_report.py build/abilities
python3 engine/tests/human/h16b_panels.py
```

The optional second argument to the report script is a directory containing extracted `base` and `probe` shard trees, `keeper-old.csv` from the H14 lead and `final-{old,new}-{base,front}-{1,2,3}.csv` from `cx_minute`. The sample commands are in `engine/tests/human/h16b.sh`. The free-play comparison predates the additional lab-only schedule. For the no-form check, omit only the new stoop candidate in `reach_plan` and compare retained logs with the same compiler and environment.

## Proposals for the lead and owner

No entries in this table have changed existing standards. The evidence supports a throwing reference comparison. Direct trained-to-elite endpoints for the other skills remain unproven.

| Today | Human evidence | Proposed interpretation or next test | Effect on map |
|---|---|---|---|
| Standing arm 13.75–30.0 m/s at .5–1 | [Gorostiaga et al. 2005](https://pubmed.ncbi.nlm.nih.gov/15776339/), amateur 21.8 ± 1.6, elite 23.8 ± 1.9 m/s standing. Three-step 22.9 ± 1.4 and 25.3 ± 2.2. | Record group means at .748 and .809 on today's line. If .5 and 1 must denote group means, compare 21.8–23.8 in a future lab. Group means are not human limits. | Endpoint speeds would move +8.05 and −6.20 m/s. The weak end gains range and the high end loses it. No flight rerun at hypothetical values. |
| Angular noise .6°–2.1°, .7 predicts .230 m mean radial command error at 7 m | [Handball throwing study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4723160/), 32 amateur men, 7 m with approach, untaped 28.0 ± 5.4 cm. | Retain the line pending stationary and moving tests in both cohorts at equal effort. The study includes approach and delivery error. | Compare like-for-like endpoint error before assigning an elite slope. No multiplier from a catch rate. |
| Palm SD 40–10 mm, catch midpoint 20–30 m/s | [Goalkeeper timing study](https://pubmed.ncbi.nlm.nih.gov/33382753/) reports changes under visual delay. It does not identify the motor variance or capacity curve. | Measure timed palm position with the path provided, then relative speeds and grip separately. | Separates hand-edge losses from true speed limits. No defensible replacement endpoints yet. |
| Vision half-angle 70–90°, fixation transverse SD 65–22 mm at 10 m | No matched trained-to-elite localisation data identified. Visual delay experiments confound processing and movement. | Measure angular, depth and velocity errors independently at known gaze angles. | Separates missing sightings from noisy corrections to a known appointment. |
| Passive hip and knee limits used together, assumed down and up times | CDC passive data above, no dynamic pickup timing established | Measure moving flexion, support speed and eye path during collection. Also replay lateral crossings allowing the motor to retain a gentler braking profile. | Tests the two remaining scheduled reversals and the gap between geometric reach and normal pickup. |
