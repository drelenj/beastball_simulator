# OWNER BRIEFING

1. **TESTED** the H7 repair and CX-H8 on paired starts. Long running catches rose from 46 to 87 out of 96. The largest observed change came from the receiver keeping a reachable meeting.
2. The receiver can take a descending ball before it hits the ground even when the pass was aimed beyond his passer’s airborne range. Carry and catch choices both get credit for the open run ahead.
3. **FAIL** on calibration for standing and free receivers. Open 3v2 intended catches fell from 17 to 13 in 48 starts. The small-sided result does not establish a general match improvement.
4. The route calibration requirement is still open. The older P1 moving-facing control still imposes reverse hips. That drill is separate from the PL1 gate.
5. Review the common-clock change and the receiver controls separately. Investigate the forecast against the observed contact leg before using the forecast as a guide to match play.

## Evidence and gates

Base [5d365ae33](https://github.com/drelenj/beastball_simulator/commit/5d365ae33) passed [Linux and Windows](https://github.com/drelenj/beastball_simulator/actions/runs/51484466600). [Engine CI](https://github.com/drelenj/beastball_simulator/actions/runs/51486980666) passed on both platforms. Local Release CTest passed 12 core cases plus the roster binding and a repeat of decisions. Standards scan passed. The H7 Keeper reference, 94 certified actions and replay checks passed. The simulator, reference files, physical standards, ball, throw error, hand windows and grip law are unchanged.

The requested H7 reproductions matched. PL1 offsets 720000, 730000, 740000 and 750000 gave 204/288 (85 standing, 63 free, 56 called). This included 43/96 long runners. Standing offset 380000 gave 899/960. PL2 on offsets 320000 and 330000 gave 106/144 and 98/144 intended catches. Offset 410000 gave TL1 170/336 and T2 333/360. Solo scored 400/400. The fresh trials below are separate.

| Gate | H7 final | H8 | Result |
|---|---:|---:|---|
| Long free and called, 0.70 arm | 46/96 | 87/96 | PASS, +42.71 percentage points, paired 95% interval +31.95 to +53.47 |
| Other PL1 | 155/192 | 159/192 | PASS, +2.08 points |
| Standing estimate vs caught | 74.1% vs 89.6% | 74.3% vs 88.5% | FAIL, 14.2 points low |
| Free estimate vs caught | 64.6% vs 69.8% | 69.8% vs 93.8% | FAIL, 24.0 points low |
| Called estimate vs caught | 73.5% vs 50.0% | 77.5% vs 74.0% | PASS, 3.5 points high |
| Fresh standing | 901/960 | 908/960 | PASS |
| TL1 / T2 / TL2S tackles | 167/336, 319/360, 240/336 | 167/336, 319/360, 240/336 | PASS |
| Solo carry goals, fixed 400 | 400 | 400 | PASS |
| Base fixture median CPU s | 1.340 | 1.394 | PASS, 1.040× |
| Front fixture median CPU s | 3.332 | 3.349 | PASS, 1.005× |

PL1 uses seeds 820001–820072 and the same suffixes on 830000, 840000 and 850000. Standing uses 890001–890960 (offset 880000 plus the harness's 10000). TL drills use offset 860000. Solo uses the fixed suite. Pair by seed. Long gains/losses were 43/2. Intervals use the mean of paired 1/0/−1 changes ± 1.96 sample SE. CPU is the median of three interleaved process-time runs per build and layout, two 2 s scenes and 308 decisions each, excluding startup. Other jobs ran concurrently. All four regression drills retained every individual ending. Four rows each in TL1 and TL2S differed in terminal coordinates, timing or counts. T2 and solo play rows were identical.

### Fresh PL1 intended catches, 24 per cell

| Start | H7 standing | H8 standing | H7 free | H8 free | H7 called | H8 called |
|---|---:|---:|---:|---:|---:|---:|
| 5 m | 20 | 18 | 22 | 22 | 10 | 10 |
| 10 m | 21 | 21 | 18 | 24 | 19 | 18 |
| 15 m | 22 | 22 | 14 | 23 | 6 | 20 |
| 20 m | 23 | 24 | 13 | 21 | 13 | 23 |
| All | 86 | 85 | 67 | 90 | 48 | 71 |

Overall 201/288 to 246/288. [Review and drill inventory](REVIEW.md) covers all six changes, the four named plays, the chest misses and delivery. [Appointments](appointments.csv) gives each post-release receiver decision on the four plays. [Diagnosis](diagnosis.csv) counts leg changes and first contacts on losses. Family 21 is Meet. The measurement arm and the hidden-state twin are separate. The twin also checks the new commitment flag and absolute time.

### Pass choice and live comparison

| Drill | H7 starts with pass | H8 starts with pass | H7 target catches | H8 target catches |
|---|---:|---:|---:|---:|
| PL2 2v1 | 140/144 (97.2%) | 142/144 (98.6%) | 106 | 114 |
| PL2 3v2 | 143/144 (99.3%) | 143/144 (99.3%) | 98 | 97 |
| Open 3v2 | 40/48 (83.3%) | 38/48 (79.2%) | 17 | 13 |

PL2 directs passing. The open comparison frees the handler and support runners on the first two mirrored repeats per cell per offset. Both retain the same initial positions and stop at the first pass result or play ending. Two H7 PL2 catches went to another teammate. Open 3v2 had 23 to 25 loose, 5 to 8 tackled, 1 to 0 grounded without credit, two goals in each. No stalls observed. [All endings](endings.csv) includes the repeated 960 and diagnostic series. [CPU](cpu.csv) includes each timing.

### Throw Power, 96 long free and called starts

Only the passer's Throw Power rating changes within a build. Times are means from release to result. Distance is horizontal from release to the selected endpoint. D, L and B count direct, loft and bounce choices.

| Power | H7 catches | H7 time s | H7 m | H7 D/L/B | H8 catches | H8 time s | H8 m | H8 D/L/B |
|---|---:|---:|---:|---|---:|---:|---:|---|
| 0.70 | 46 | 2.005 | 29.93 | 11/1/84 | 87 | 1.753 | 30.17 | 2/0/94 |
| 0.85 | 66 | 3.357 | 35.87 | 0/78/18 | 87 | 3.306 | 35.86 | 0/78/18 |
| 1.00 | 71 | 4.317 | 40.01 | 0/96/0 | 73 | 4.314 | 40.01 | 0/96/0 |

[Power by route and start distance](power.csv) reports every cell, estimated probability, arc counts, planned duration, actual time, release speed and unheard calls. [Paired effects](effects.csv) includes gains and losses.

- **Same launch control.** With H7 delivery pricing and the H8 receiving build, all 288 launch positions, velocities, spins, endpoints, release times, receiver starts and warning deliveries matched H7. Long catches went 46 → 85 (+41 recoveries, 2 losses). The full build then added a net two. This isolates the receiving changes together, including the receiver’s valuation of the catch.
- **Power alone on H7.** Raising the rating to 0.85 or 1.00 added 20 or 25 catches relative to 0.70. These are alternative interventions on the same losses. The effects cannot be added. With H8, 0.85 made no net difference and 1.00 lost 14. The stronger passer selected different arcs. At full power H8 expected just 21.4% and caught 76.0% on these long starts.
- **The range distinction.** Maximising zero-spin upright overhand flight to the observed target heights gives 30.98–31.06 m at 0.70. H7 selected 45 endpoints beyond that envelope, all bounces with an earlier drop named. Mean endpoint 33.03 m, intended drop time 1.72 s, terminal time 2.48 s. Forecast 58.4%, caught 26/45. H8 selected 46 beyond the envelope and caught 42/46 against 68.9% believed. On all long starts the ball actually hit the ground before resolution 50 times in H7 and once in H8.
- **Shorter choices.** [Alternatives](alternatives.csv) compares the chosen throw with the best EP throw to the same runner at least one capture window shorter, measured from the passer's body in both cases. Only two beyond-envelope choices in each build had such a retained alternative. Across 96 long starts H7 had 49 shorter alternatives, H8 had 52. None had higher raw EP. At exact full requested effort H7 had 6 throws, 4 with a shorter alternative (57.8% believed, 2/6 caught across all six). H8 had 4, 3 with a shorter alternative (64.7% believed, 3/4 caught). Missing alternatives mean none in the evaluated menu, not proof no shorter physical solution exists.

### Fit and reproduction

The fitted reception file holds only counts from 576 separate training throws. Reached means first physical hand or body contact. Before the floor, 370/458 secured. After impact, 45/97 secured. The relative response is **0.5743**. The remaining 21 were untouched. Classifying by closest palm time instead moves 12 losses to the first leg and gives 0.6725. That explains why the estimate depends on what counts as reaching a leg. The model uses the impact preceding contact. It leaves the physical catch law alone. The former 0.7 standards entry is unused.

From the repo root, run `W=/absolute/new/scratch bash engine/tests/human/h8_reproduce.sh` with full history, CMake, a C++20 compiler and Python 3.12. It builds separate variants, checks the training counts and paired launches, and regenerates the tables. The component runs were exercised separately. Timing is machine-dependent.

## Proposals for review

1. Measure forecast losses from the catch point to the first real contact on the same launch. Separate unreachable mass from a hand that arrived but missed, especially on free routes and high lobs.
2. Review the decline in open 3v2 on a larger independent sample before drawing conclusions about offensive value. Keep the imposed pass drill as a skill check.
