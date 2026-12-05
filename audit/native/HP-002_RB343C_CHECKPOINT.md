# RB-3.43c checkpoint

## OWNER BRIEFING

1. The build adds BASE ZONE and includes the verified snap-flight BLOCK, JET protection and R2 fixes.
2. Native keeps two defenders in MAN on the snapper and receiver and sends the other nine to distinct zone anchors at the snap.
3. The new sweep covers 5,700 drives. The earlier all-drop sweep remains available for audit.
4. See the gates below.
5. Review the rerun's paired tables with the lead reviewer.

## BASE ZONE update

**DESIGN COMPLETE / IMPLEMENTED / TESTED.** This update builds on the verified
RB-3.43c checkpoint at `027331d541757b530ae67c6954a3ac7a806c30ba`, descended from the
requested RB-3.43ab base. Implementation `6f6d53a0dd6541c4813405733be4ee8316135b45`.

- The alignment at the line is the existing man-on-man setup in both mirrors.
  The snapper's and receiver's defenders retain their MAN assignments throughout the play.
- The other nine defenders are assigned one-to-one to the quarter, halfway and
  three-quarter depth rows from the neutral-zone edge to the point 21 m from the
  defended goal centre. The lanes are y = 16.7, 50 and 83.3 m. The existing ZONE
  directives and MAN ball-yield checks apply to their respective defenders.
- Both jobs become available when the snap is released. The 57-cell schedule
  uses `BASE_ZONE` and excludes the archived `ZONE_DROP` scheme.
  R-opp20 and R-opp10 still run the FREE comparator and MAN defence.

| Gate | BASE ZONE result |
| --- | --- |
| a) Full suite | `python3.13 -m pytest -q b1 native` completed with 972 passed, 23 subtests passed in 804.45s (0:13:24). |
| b) Legacy rows | All six trace, state and config rows matched byte for byte. |
| c) No-tactics reference | FINAL2_K10 Garvian–Ala seed 1 reproduced 46–92 with the original trace, state and config digest. |
| d) Determinism | All 26 pilot records matched across one and four lanes with CPU time excluded. The 25 cases outside BASE ZONE also matched the earlier pilot. |
| e) Rule and pilot tests | 44 focused tests passed. The 26-drive pilot recorded zero R2 and zero R3 violations. S40 BLOCK was offered and chosen in flight under all three schemes. |

[New pilot records and gate logs](rb343c/base-zone).

[Actions run 47547853253](https://github.com/drelenj/beastball_simulator/actions/runs/47547853253)
completed from launch commit `484510c9c601f649282587202be8e2024060f942` on
`codex/lab-run-43-3`. The results commit `5b117a782253d55e0375a1685430229b2e20d4dd`
contains all 5,700 expected drive records and the
[paired tables](https://github.com/drelenj/beastball_simulator/blob/5b117a782253d55e0375a1685430229b2e20d4dd/audit/native/lab43/RESULTS-43.md).
The raw records contain zero R2 and zero R3 violations. The 4,200 FREE and MAN
records matched the earlier RB-3.43c run with CPU timing excluded. This
comparison includes all 200 JET drives. At S40, each defence had 1,120
BLOCK offers and 1,120 choices while the snap was in flight.

| JET defence | Drives | Attempts | Completions | Interceptions | Drops | Fallbacks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FREE | 100 | 98 | 46 | 48 | 4 | 2 |
| MAN | 100 | 98 | 49 | 43 | 6 | 2 |
| Total | 200 | 196 | 95 | 91 | 10 | 4 |

[Hosted raw-record recount](rb343c/base-zone/hosted-counts.json) and
[record comparison](rb343c/base-zone/hosted-comparison.json).

## Original RB-3.43c build and all-drop reference


- Base `bbb47779ffcea09c1e4d32cd6c1ac45d3d6ccb13`. Implementation `00f2764d1b37734b1389677abd982330ce313986`. Branch `codex/rb-3-43c`.
- The schedule retains 57 cells, seeds 1–50 per mirror, median teams, and the 3.048 m generic Keeper.
- Local environment CPython 3.13.5, NumPy 2.2.4 and OpenPyXL 3.1.5. Actions uses the inherited NumPy 2.5.3 and OpenPyXL 3.1.5 pins.

| Change | Status | Scope |
| --- | --- | --- |
| Snap-flight BLOCK | DESIGN COMPLETE / IMPLEMENTED / TESTED | The assigned receiver is the provisional protected player for both formed snap types. The `restart_release` event starts this job. The ordinary receiver's later pass or shot can still end it. VERT still starts at the end of the snap hold. |
| JET protection | DESIGN COMPLETE / IMPLEMENTED / TESTED | The nine other active field players, including the snapper, are assigned BLOCK from the snap. The designated receiver and JET runner have their own jobs. On a completed shovel, the runner becomes the protected player and the normal four-second clock starts at the catch. The receiver can then block for the runner. |
| R2 leak | DESIGN COMPLETE / IMPLEMENTED / TESTED | A block's actual locomotion waypoint stays on its legal side of the neutral zone during authored snap holds. The crossing judge and offside sanction remain in use. |

## Diagnosis

All three RB-3.43ab violations reproduced. The offender in each was the snapper. He was placed at the line with zero longitudinal velocity. A newly admitted freelance `block` intent then caused the block motor to calculate a waypoint beyond the line. The issue was downstream of the PRISM aim clamp and affected BLOCK, VERT and FREE lineups. It did not originate in formation placement or residual momentum.

| Drive | Player | Snap line x | First observed block waypoint x | R2 at match ms |
| --- | --- | ---: | ---: | ---: |
| R-50 BLOCK/MAN N 28 | A:field-05 | 64.616 | 70.891 | 67644 |
| S40 VERT/FREE M 22 | A:field-01 | 62.438 | 68.707 | 66710 |
| R-opp30 FREE/MAN M 42 | A:field-05 | 81.261 | 87.544 | 73000 |

The snap-40 receiver is 10 m behind the line and the defence begins 20 m beyond it. In the previous build the assigned job waited for the hold to finish and then required a believed carrier plus a nearby defender. The tested receiver's first ordinary pass after securing the snap was the event logged as `release`. The official snap itself was logged as `restart_release`.

## Implementation decisions

A blocker screens the closest perceived eligible opponent during a designated protection job. The job can hold the screening lane when no legal opponent is visible. Target selection uses observations and the public receiver assignment. It uses the public formation spot when the assigned receiver has no track during the snap. Ordinary contact legality still applies when the motor admits or executes a block. The task's informal other-ten count corresponds to nine field blockers from the snap with the roster of 11 active field players and two other jobs. The receiver can become the tenth blocker after the catch.

The R2 waypoint correction uses the same 0.5 m margin already used for the authored PRISM movement clamp. It applies to block commands associated with an active authored formation, including incidental blocks from FREE and VERT actors.

## Original gates

| Gate | Result |
| --- | --- |
| a) Full suite | `python3.13 -m pytest -q b1 native` completed with 960 passed, 23 subtests passed in 783.99s (0:13:03). |
| b) Legacy rows | All six 3,000-step trace, state and config rows matched byte for byte. |
| c) No-tactics reference | FINAL2_K10 Garvian–Ala seed 1 finished 46–92. The score, trace, state and config digest matched the RB-3.43ab record byte for byte. |
| d) Determinism 1 vs 4 lanes | All 26 of 26 decompressed pilot records matched with CPU time excluded. |
| e) Rule and pilot tests | 9 targeted tests passed. In 26 pilot drives, zero R2 or R3 violations. |

[No-tactics replay](rb343c/gates/final2-k10.json), [legacy rows](rb343c/gates/legacy-hashes.txt), and [targeted test log](rb343c/gates/ruling-tests.txt).

## Pilot and hosted evidence

The 26-drive pilot includes the three reported R2 cases, one S40 BLOCK drive per defence, and 20 JET drives covering both defences and mirrors at seeds 1–5. It recorded zero R2 and zero R3 violations. Each S40 defence saw 10 BLOCK offers and 10 choices while the snap was in flight.

S40 VERT/FREE M 22 retained the RB-3.43ab first-play result exactly, with 22.438 m gained before the tackle. Its reported R2 entry was on a later snap and did not recur. The VERT timing test also checks that the job begins only after the hold ends.

| JET defence | Drives | Attempted | Completed | Intercepted | Dropped | Fallback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FREE | 10 | 8 | 8 | 0 | 0 | 2 |
| MAN | 10 | 8 | 6 | 2 | 0 | 2 |
| Total | 20 | 16 | 14 | 2 | 0 | 4 |

Counts use the first JET snap in each drive. The raw record retains later snaps as well. See [pilot data](rb343c/pilot), [reproducible pilot counts](rb343c/gates/pilot-counts.json), and [lane comparison](rb343c/gates/lane-comparison.txt).

[Actions run 47542952434](https://github.com/drelenj/beastball_simulator/actions/runs/47542952434) completed successfully from launch commit `1b5f7a1e1f7fdf6285acf51a5f11e7e21d272cf8`. The published results commit `25adab44febf58c56559fd5bd52edfa66ad960d2` contains all 5,700 expected unique drive records and the [paired tables](https://github.com/drelenj/beastball_simulator/blob/25adab44febf58c56559fd5bd52edfa66ad960d2/audit/native/lab43/RESULTS-43.md). Recounting those raw records found zero R2 and zero R3 violations.

At S40, the BLOCK directive was offered and chosen 1,120 times during the snap flight under each of FREE, MAN and ZONE. First-snap shovel outcomes across all 200 JET drives follow.

| JET defence | Drives | Attempts | Completions | Interceptions | Drops | Fallbacks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FREE | 100 | 98 | 46 | 48 | 4 | 2 |
| MAN | 100 | 98 | 49 | 43 | 6 | 2 |
| Total | 200 | 196 | 95 | 91 | 10 | 4 |

[Recount from the published raw records](rb343c/gates/hosted-counts.json).

## Reproduction

From the repository root with CPython 3.13:

```bash
export PYTHONPATH="$PWD"
python -m pytest -q b1 native
python -m native.rulebook.scoring_audit --legacy > legacy-hashes.txt
cmp legacy-hashes.txt native/evidence/rb3-reach/legacy-hashes.txt
python -m audit.native.rb345.reference ref.json
cmp ref.json audit/native/rb343ab/gates/final2-k10-one.json
python -m audit.native.lab43.pilot343c pilot-one
for lane in 0 1 2 3; do
  python -m audit.native.lab43.pilot343c pilot-four --lanes 4 --lane "$lane"
done
```

Run `python audit/native/rb343c/measure.py pilot-one` to reproduce the pilot counts. Compare matching decompressed pilot records with `cpu_s` removed. The diagnosis trace is in [raw RB-3.43ab diagnosis](rb343c/gates/diagnosis-rb343ab.txt).
