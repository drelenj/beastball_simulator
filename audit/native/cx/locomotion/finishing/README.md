# Beastball • Passing and finishing

This standalone C++20 experiment links the previous footwork and coverage prototypes to CX throws, ball flight and scoring. Two actions from the handball footage drive the design. A receiver can take a lob in the air and shoot before landing. A runner can also receive on the ground and choose whether to jump through the next lane.

**The best reason to jump in this set is a raised block.** When the lane is open, the receiver can finish on the ground. In the passing drills, a mistimed jump can also take the hands away from an otherwise catchable ball.

## Film references

The times are positions in the two supplied edits. The footage identifies an order of actions. Speeds, distances, catch volumes and reaction times below come from the engine or the experiment. The edits contain slow motion and camera movement, so video seconds do not establish game timing.

| Edit | Visible sequence | Beastball experiment |
|---|---|---|
| A • 06-53-34, 0:01.3–0:03.1 | A white runner receives, moves the ball along the outside and a wing rises past a defender. | Start the replay with that wing in possession. The preceding exchanges are context. |
| A • 0:03.1–0:06.6 | The wing extends the throwing arm in the air. The ball passes high across the face of goal while the keeper reaches. | Send an overhead lob to the far wing. Aim at the moving hand position plus a called jump height. |
| A • 0:06.6–0:09.3 | The opposite attacker reaches up in the air, brings the arm through and finishes as the keeper spreads. | Require a catch, windup and release during the same jump in the reference play. |
| B • 06-54-59, 0:31.7–0:35.9 | Green 19 drives laterally and elevates as the defender raises both arms. | Compare a grounded release and a jump with one fixed block schedule. The grounded variant is an experimental control. |
| B • 0:52.6–0:55.6 | The ball moves wide to 88, who comes inside toward the defensive line. | Motivate a diagonal approach with a tracking defender. |
| B • 1:28.3–1:31.1 | A pass reaches 79, who gathers, rises between defenders and releases as the keeper spreads. | Test the moving catch, then isolate a separate central shot against the keeper. The save in the replay is a simulated counterfactual. |

## Read the replay

The plan view faces the attacked goal. Green P is the passer, R is the receiver and S is a shooter starting with the ball. Coral D marks the defender. Purple K is the keeper. A ring marks elevation off the ground. Gold traces free flight. The height chart shows the ball in green during possession and gold in flight. The front view projects the shot onto the semicircle while it travels. Only crossing the line counts. Marker sizes are symbolic. The diagram plays at approximately 0.4× speed with holds. The labelled reference times link actions to the source edits.

| Reference play | Catch time | Shot time | Release height | Release range | Launch speed | Result |
|---|---:|---:|---:|---:|---:|---|
| Wing relay | 1.224 s | 1.663 s | 2.91 m | 4.92 m | 26.08 m/s | 2 points |
| Diagonal pass | 0.922 s | 1.426 s | 3.06 m | 6.33 m | 23.52 m/s | 2 points |
| Grounded attempt | — | 0.564 s | 2.15 m | 11.40 m | 24.42 m/s | Blocked |
| Over the block | — | 0.564 s | 3.06 m | 11.40 m | 24.32 m/s | 3 points |
| Central shot | — | 0.564 s | 3.06 m | 11.40 m | 23.77 m/s | Saved |

The reference relay peaks at 3.63 m. The receiver is 0.58 m off the ground when securing the ball and 0.77 m above ground at release. The 439 ms between catch and shot includes CX load and action time. The diagonal runner covers about 1.76 m during the intended 490 ms flight. Nominal examples use accurate launches and secure a catch on entry into the hand window. The sweep below adds uncertainty.

## Trials with throw and catch variation

Each of 19 configurations uses seeds 0 through 99. Within a comparison, corresponding seeds share their random streams. Randomness comes from CX angular and speed dispersion and a grip draw following entry into the catch window. The same two initial layouts, prescribed approach lines and fixed receiving offsets make these narrow development tests. These are counts per 100 attempts. No footage-derived success rate or match prediction is implied.

| Comparison | Catches | Goals | Main failure |
|---|---:|---:|---|
| Wing, lead and time the jump | 37 | 37 | 39 misses of the hand window, 23 cuts and 1 drop |
| Wing, take off 100 ms later | 17 | 14 | 3 catches leave the requested shot outside motor limits |
| Diagonal, lead the runner | 61 | 61 | 32 cuts and 7 missed windows |
| Diagonal, no receiver jump | 62 | 62 | Similar outcome with a clear lane |
| Diagonal, take off 100 ms early | 12 | 12 | Hands rise before the pass arrives |
| Aim at the current hand location | 0 in each drill | 0 | Receiver keeps moving |
| Ground shot into raised block | — | 0 | 100 blocks |
| Jump against same block | — | 55 | 17 blocks and 28 outside the opening |
| Central shot with blocker aside | — | 1 | 99 saves |
| High outside shot with blocker aside | — | 70 | 30 outside the opening |

**What to carry into the simulation.** Compare a lead point and a catch height together. Reserve enough time after the catch for a legal motor request. Choose a jump when the predicted lane needs the extra height. Compare the entire ball against the curved goal opening before valuing a high corner. When a planned shot is infeasible, a match policy could try another target or hold the ball. This experiment ends that trial and records the failure.

## Model boundaries and provenance

- The bundled source subset is from drelenj/beastball_simulator, commit 3f448c4a58c6c3c913f50965a1480e5a8d2f322d, the same CX-H12 snapshot used for the footwork prototypes. The existing repository was left unchanged. The package uses its Beastball 2.1 section 13 profile and physical-v2 human settings. The ball is 0.20 m in diameter and 0.45 kg. The opening has radius 3 m. A shot must cross with its centre at least 0.10 m high and within 2.90 m of the centre of the semicircle.
- The engine scores from the horizontal distance of the release hand to the goal centre. Its thresholds are 7 points below 3 m, 2 from 3 to below 10 m, 3 from 10 to below 20 m and 4 from 20 m. No carry or rebound is simulated. Neither the full officiating system nor a match clock is present.
- The local goal is x = 0 with positive y to the attacker's left and z vertical. Convert to CX field coordinates for scoring. The tick is 1 ms. All ratings are 0.85. Steps, body travel and jumps use the existing ground controller and cx::move. The two passing plays use Cover with delayed receiver positions and velocities. The long-shot defender follows a fixed block schedule, taking off at 525 ms, or stands aside in the keeper test.
- For the lob, plan from current receiver velocity over 785 ms and add 0.60 m of lift. For the diagonal feed, project 490 ms with no lift. A fixed hand offset follows the body. The two-hand window radius is 0.17 m. CX Handling supplies grip probability for ready hands from relative speed and airborne status. The visual gather interpolates to the throwing hand. There is no articulated palm tracking, catch recoil or body collision solver.
- For each throw, solve a desired initial world velocity with the CX free-flight integrator. Subtract body velocity and account for the motor power factor. Reject commands outside the motor's angle or power limits. CX Throwing supplies the actual hand position, launch, movement cost and dispersion. Flight uses gravity and speed-dependent drag with zero spin. Passes and shots run freely after release. The shot target and desired flight time are called inputs. The shooter adjusts the release at the end of the windup using the current pose. There is no autonomous pass-versus-shot decision.
- The keeper samples ball position every 50 ms with a 160 ms delay, shades toward possession and projects a shot laterally from measured velocity. The keeper brakes before reversing. A hit within a simplified raised or spread reach envelope ends the trial. A save or cut means geometric interception only. Full hands, dives, deflections, second chances and recovery remain untested. The lob passes in front of the keeper in plan view. The animation does not establish that only a lob could clear the keeper.
- The experimental window is narrow and the receiver does not adjust the hands or route to a poor pass. This makes the no-lead control particularly severe. The same jump can help against a blocker and hurt a reception. The ideal reference plays and simplified keeper also make several finishes unusually reliable after a catch. Do not use these counts as training labels for match success.

## Reproduce

Use Linux, a C++20 compiler and a linker supporting section garbage collection. Run `sh run.sh` in the extracted directory. It builds the isolated subset in a temporary directory, runs the trials, and exits with an error on failed checks. To render the silent replay use `python3 replay.py replay.mp4` with Pillow, FFmpeg, libx264 and DejaVu fonts. The supplied render also uses Inter and Barlow Condensed where installed.

- `attacks.hpp` contains the launch planner, possession sequence, challenge tests and keeper. `finish.cpp` contains the paired variations and verification checks. `actors.hpp`, `footwork.hpp` and `coverage.hpp` supply shared movement logic.
- `results/paths.csv` contains samples every 10 ms plus event ticks. Stages 0–3 are setup, pass, possession and shot. The p, r, b and k prefixes identify passer, receiver, blocker and keeper. Unprefixed x, y, z locate the ball. Ignore the unused passer on solo shots.
- `results/references.csv` contains unperturbed runs. A time of −1 means the action never occurred. `results/replicates.csv` contains 1,900 seeded trials. The trigger error is the closest sampled hand distance through first contact or termination, with −1 for no pass. `results/sweep.csv` groups outcomes. The label feet means aim at the present hand position. Ground disables the receiver or shooter jump. Early and late shift takeoff by 100 ms. Offset changes the central aim to the outside target.
- `results/checks.txt` records 37 checks including seeded repetition, airborne release, shot timing, defensive stops, goal boundaries and scoring thresholds. These checks verify behavior under the stated assumptions.
