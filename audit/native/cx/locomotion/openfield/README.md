# Beastball • Open-field breaks

**Send one runner ahead and keep one behind.** When the deep defender follows the carrier inside, the wing can receive beyond the pressure. When the wing is covered, the chaser’s angle determines whether the trail runner is available. A carrier who has time to plant can also cut through without throwing.

The experiment begins 42 m from the centre of goal. Three attackers face a closing defender, a second defender and a pursuing chaser. It ends at controlled entry into the 20 m Keeper Zone, first defensive reach, or a failed pass. It tests how to get to a finishing opportunity. No points are awarded.

## What the film supplied

The source is the uploaded 07-05-35 rugby edit. These timestamps refer to the edit, including camera cuts. All drills are constructed examples. Film establishes the order and spacing of actions qualitatively. No pitch calibration, joint tracking or speed estimates were taken from broadcast frames.

| Film | What to watch | Beastball adaptation |
|---|---|---|
| 0:23–0:29 | Blue moves the ball wide, a carrier steps through two converging defenders, and 14 stays outside in support. | Compare staying on the initial line, an inside plant, and a forward pass to a wing already beyond the carrier. |
| 1:57–2:00 | A dark-shirted runner has outside help as gold shirts close from inside. The break continues up the flank. | Change the second defender’s assignment and test whether a marker staying wide can reach the lead pass. The denial in the replay is hypothetical. |
| 2:22–2:26 | The ball carrier attracts the last defender while another runner arrives in support. The ball changes hands at close range. | Preserve an outlet behind the carrier on the opposite side of the break. The experiment widens the exchange and uses a moving overarm throw. |

## How to read the replay

Up is toward goal. The grid has 2 m spacing. Letters mark the original carrier C, wing W and trail runner T. The gold ring shows possession. Coral indicates defensive pursuit. During a pass the dashed line gives carrier depth at release, the open target circle marks the projected runner and the solid gold trace shows actual flight. The ball is shown symbolically while held. Gain is measured downfield from the carrier’s starting point. Playback is approximately half speed with holds. The final comparison uses fresh layouts.

| Chapter | Reference result |
|---|---|
| Stay on the line | The carrier gets within 0.95 m of a defender at 0.982 s after gaining 8.14 m. |
| Send the wing ahead | The same start produces a release at 0.839 s, catch at 1.290 s and zone entry at 2.281 s. The closest defender is 9.34 m away at the catch. |
| Test the same pass | With deep outside coverage, a defender reaches the ball at 1.284 s before the catch window opens. |
| Find the trailing runner | The inside runner catches at 1.255 s and enters at 2.992 s with 4.13 m of clearance. |
| Keep it and cut inside | With the first defender shaded toward the wing, the carrier plants, redirects and reaches the zone at 2.758 s. |

## The ball and the forward pass

The CX-H12 profile supplies a 0.200 m diameter, 0.450 kg ball. The engine’s handling shape field is unspecified. This experiment uses the engine’s spherical approximation for drag area, clearance and defensive reach. It makes no assumption about an oval ball’s orientation or spin. Flight uses gravity, speed-dependent drag and zero spin. There is no bounce or loose-ball phase. A test changes diameter within the supplied range and checks that both drag and the two-hand window respond.

The runner’s position, arm contribution and world velocity answer different questions. Positive x is downfield. All three quantities are recorded at release.

| Reference pass | Receiver relative to carrier | Intended additional lead | Ball x speed relative to passer | Ball x speed over ground |
|---|---:|---:|---:|---:|
| Wing | +4.36 m | 3.96 m | +11.19 m/s | +17.55 m/s |
| Trail | −2.77 m | 3.66 m | −1.85 m/s | +3.48 m/s |

The wing starts ahead and is led farther upfield. In the trail exchange, runner momentum makes the ball move forward over the ground despite a backward arm contribution. The experiment permits either direction and never applies a rugby eligibility test.

## Results

Each cell counts controlled entries. Every column replays the same starts as its neighbors. The calls are straight carry, inside cut, forward lead and trail pass. Two policies select among the latter three. A setup is a group of test cases, so a fraction here is specific to this drill.

| Defensive setup | Starts | Straight | Cut | Forward | Trail | Spacing read | Pressure read |
|---|---:|---:|---:|---:|---:|---:|---:|
| Draw inside | 90 | 0 | 30 | 73 | 2 | 73 | 82 |
| Mark the wing | 90 | 0 | 30 | 8 | 78 | 78 | 85 |
| First defender shaded wide | 90 | 0 | 90 | 8 | 78 | 90 | 90 |
| Mixed development starts | 120 | 0 | 88 | 48 | 42 | 80 | 99 |
| Fresh mixed starts | 120 | 0 | 79 | 43 | 41 | 73 | 91 |

**The forward pass adds a way out.** Across the 240 mixed starts, a forward pass was the only one of the four calls to produce entry in 19 cases. The corresponding figures were 18 for the trailer and 69 for the inside cut. These are retrospective comparisons. On the fresh 120 starts, at least one call worked in 100. The pressure rule found 91 of those, selecting the cut 90 times, the lead 17 times and the trail 13 times. A successful catch alone can be misleading. In the wing-marking set, 39 forward balls were caught but defensive reach ended 31 of those carries.

**Timing and hands both matter.** Starting the wing throw 200 ms later in the draw set reduced entries from 73 to 19. Pressure stopped 60 of those 90 delayed releases before the throw. Keeping the hands fixed lowered the original 73 entries to 17. That large difference is a reason to validate the hand model with closer footage. The 25 cm allowance is a design assumption and the receiver sees samples without visual noise.

### Decision model

Both policies use one snapshot at 200 ms and commit at 400 ms. They have access to the observed positions of all six players. The spacing read cuts if the first defender is more than 2.35 m toward the wing relative to the carrier. Otherwise it leads the wing when the second defender is more than 2.25 m across from the wing, and uses the trailer in the remaining cases.

The pressure read adds closing speed, defender depth, direction and chaser position. It estimates time to reach under 4 m/s² of additional closing acceleration. It regards the wing as open if the second defender is less than 15 m ahead and moving inside faster than 1 m/s. The inside lane is treated as open if the chaser is less than 3.4 m across on the trail side. It cuts when the first defender shades more than 1.8 m toward the wing, more than 0.89 s remains before estimated reach, or neither pass is open. Otherwise it uses the trailer if clear and the wing is marked or time is below 0.76 s. The remaining choice is the forward lead.

The pressure rule was developed after inspecting the first mixed set. The second set uses fresh layout and throw seeds from the same generator. The rule is hand-authored and specific to these routes. Straight carry runs toward a closing defender in every start, which explains its poor showing. The comparison does not establish a universal preference for cutting.

### Movement and contact

- The source subset comes from drelenj/beastball_simulator at commit 3f448c4a58c6c3c913f50965a1480e5a8d2f322d. It uses Beastball 2.1 section 13 and physical-v2. This is a standalone prototype. It leaves the main repository unchanged.
- Local +x points toward the attacked goal at (42, 0), +y is left and z is height, in metres. Actors use the average body profile and 0.85 ratings. CX updates movement every millisecond. A step controller alternates support at 155–230 ms intervals, limits turning on inside support and lets torso and gaze rotate separately. Turning to throw can reduce speed. Feet are approximated by support timing.
- The carrier opens at −8°. The cut requests +35° and 7.1 m/s for 650 ms before straightening. The two supporting runners maintain width at 8.6 m/s until possession, then angle toward goal. The actual path depends on traction, latched commands and hip orientation.
- Defenders observe every 100 ms, decide every 282 ms and apply orders 160 ms later. A short projection estimates the earliest intercept under a straight sprint. During flight they infer the targeted lane from lateral ball velocity. The first defender and chaser start on the carrier. The second may start on the wing. Nobody sees the chosen call or future trace.
- A 0.95 m centre-to-centre distance ends a carry as defensive reach. A defender can cut a pass within a horizontal radius of 0.68 m plus ball radius and up to standing reach plus ball radius. A cut implies possible contact with the pass. No tackle, interception possession, body collision, stiff-arm success, recovery, keeper or finishing action is resolved. Off-ball paths can overlap. Reach takes precedence over entry on the same tick.
- The motor takes 439 ms from exposed possession. A numerical solve aims at a projected hand point 460 ms ahead for the wing or 425 ms for the trailer. It subtracts passer velocity and checks power and elevation before release. After release the ball follows CX flight freely. The two-hand radius is 0.168 m. A receiver samples every 100 ms, projects closest approach for up to 550 ms at constant runner velocity, waits 160 ms, and moves the hand target up to 0.25 m at 1.8 m/s. The fixed-hand control removes this adjustment. The grip draw uses CX Handling and relative arrival speed.
- Reference traces use accurate launches and secure hands after geometric contact. Seeded trials use motor angle and pace variation and a grip draw. Specified runs combine three front-line shifts (−0.85, 0, +0.85 m), three wing starts (2.5, 3.5, 4.5 m ahead), and ten seeds per combination. Identical starts and random streams pair the comparisons. Deterministic carries repeat within this grid. Additional controls delay the throws or fix the hands. Mixed starts vary both front defenders’ depth together, all three defensive widths, second defender assignment and wing start. Exhaustive match states, anthropometric differences, motion capture and full match scoring remain outside this build.

## Reproduce

Run `sh run.sh` on Linux with C++20 and a linker supporting section garbage collection. It compiles to a temporary directory and regenerates the results. The run contains 2,700 grouped trials and 1,440 mixed strategy trials, plus reference plays and 77 checks. A failed check sets a nonzero exit status. To render the silent video use `python3 replay.py replay.mp4` with Pillow, FFmpeg, libx264 and DejaVu fonts. Inter and Barlow Condensed are used where installed.

- `break.hpp` contains the open-field simulation. `pass.hpp`, `actors.hpp` and `footwork.hpp` supply passing and movement. `open.cpp` defines the paired tests.
- `results/paths.csv` gives reference samples at 10 ms intervals plus release, catch and final ticks. The c, w, t, d, e, p prefixes identify carrier, wing, trail, first defender, second defender and pursuer. The a suffix means travel heading in radians. Owner −1 means flight, 0 original carrier, 1 wing and 2 trail. The unprefixed coordinates mark the ball or a symbolic held position.
- `results/references.csv` and `results/trials.csv` record action and result. A time of −1 means the event did not occur. Switch refers to the first defender’s first change of assignment. Launch fields are zero when no release occurred. Last gain and gap refer to the most recent controlled position. `results/summary.csv` groups the trials.
- `results/mixed.csv` and `results/holdout.csv` record all six outcomes for each mixed layout. `results/checks.txt` records checks on the ball, replay, motor limits, reaction order, defensive reach, possession and branch equivalence.
