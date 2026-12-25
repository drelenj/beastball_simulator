# OWNER BRIEFING

1. **The drill hid the second man.** In the old alignment H11 offered him on 0 of 565 early decisions. With the passer 5 m back and three defenders, H11 offered him on 320 of 321. H12 also recovers him from the shared play when he is out of sight.
2. **IMPLEMENTED and TESTED** on the human C++ engine. The quarterback and receivers can anticipate unseen teammates. Runners brake into cuts and time the glance back. On the new 3v4 drill, windows and reads produced 735 intended catches versus 548 with routes alone on the same 960 starts.
3. **The main value gate failed.** Windows and reads cost an estimated 0.063 expected points per start against the current routes-only control. The 95% interval runs from −0.170 to +0.045. Fewer runs scored. All three forecast averages passed, but four probability bands missed.
4. Five routes had no qualifying live arrival after excluding interrupted runs. Every route cleared 90% in the no-release control. The live result remains unproven. The model also changed the routes-only control substantially.
5. I recommend reviewing the run-versus-throw decisions on out-dig before using shared plays as evidence of a scoring advantage. Review the four forecast misses using the observed first touches.

## Evidence

Base ab45dc0ad. Fixture freeze 5cc88706. Tested engine 09910533922b364f050b18383f83cd3ff2e4c03f. The extra first-read omission is a lab selector only. See [methods and reproduction](METHOD.md), [base jobs](https://github.com/drelenj/beastball_simulator/actions/runs/51713542136), [training](https://github.com/drelenj/beastball_simulator/actions/runs/51715056702), [evaluation](https://github.com/drelenj/beastball_simulator/actions/runs/51716332595) and [Linux and Windows CI](https://github.com/drelenj/beastball_simulator/actions/runs/51716332594).

### Where the second read vanished

All rows have 240 starts. The first row reproduces the lead sample. The remaining rows share starts, with motor-derived timings. Early means 300–1500 ms while inspecting the first read. The fixed subset is part of the main 960.

| Build and alignment | Second offered / early decisions | Throws | Intended catches | Carry goals |
|---|---:|---:|---:|---:|
| H11 original standing 3v3 | 0/565 | 104 | 77 | 63 |
| H11 level 3v3 | 0/756 | 28 | 20 | 110 |
| H11 back 5 m, 3v3 | 320/321 | 210 | 188 | 10 |
| H11 back 5 m, 3v4 | 321/321 | 222 | 184 | 6 |
| H12 level 3v3 | 322/322 | 133 | 125 | 34 |
| H12 back 5 m, 3v3 | 298/298 | 218 | 196 | 12 |
| H12 back 5 m, 3v4 | 288/288 | 226 | 187 | 2 |

[Availability](availability.csv) on the full 3v4 with reads was 3,503/3,631 (96.47%) counting even exits, 3,324/3,325 before the second window closed, 3,218/3,218 during active reads and 1,177/1,177 early. **PASS** on the fixed drill. H11 was already 1,254/1,255 early there. The level and three-defender diagnostics alone would miss 95% if all exits counted. Hidden-order and evidence twins agreed in 118,640 main 3v4 evaluations and 568,739 across the [evaluation banks](boundary.csv).

### End values and outcomes

Each arm uses the [same 960 seeds](starts.csv), 120 per card and mirror. Arm a supplies routes alone. Arm c supplies windows and private progression too. EP is the attack's net value at the final spot, including the next possession. Sacks and runs describe subsets of the outcomes. A ball left loose at the drill stop has no recorded winner.

| Engine and arm | EP/start | Throws | Intended | Other teammate | Loose | Runs | Goals | Tackles | Sacks | Other groundings | Turnovers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H11 a | −1.131 | 925 | 708 | 15 | 202 | 22 | 4 | 16 | 0 | 15 | 0 |
| H11 c | −1.140 | 904 | 707 | 27 | 170 | 41 | 11 | 31 | 2 | 14 | 0 |
| H12 a | −0.988 | 819 | 548 | 13 | 256 | 127 | 31 | 90 | 2 | 18 | 4 |
| H12 c | −1.050 | 905 | 735 | 9 | 161 | 36 | 12 | 21 | 0 | 22 | 0 |

**FAIL** for H12 c minus H12 a in paired EP. **PASS** on intended receptions by card. The pooled change was +19.48 percentage points per start (95% interval +15.81 to +23.15). The answer depends on what is held fixed. H12 c gained +0.081 EP against frozen H11 a (+0.013 to +0.148) and +0.090 against H11 c (+0.013 to +0.166). Neither comparison isolates windows and reads within H12.

| Card, 240 starts | H11 a intended | H12 a intended | H12 c intended | H12 c − a per start, pp | H12 c − a EP/start |
|---|---:|---:|---:|---:|---:|
| Slant-go | 218 | 216 | 224 | +3.33 | +0.023 |
| Out-dig | 156 | 79 | 161 | +34.17 | −0.266 |
| Curl-post | 178 | 158 | 188 | +12.50 | +0.010 |
| Cross-over | 156 | 95 | 162 | +27.92 | −0.017 |

The routes-only control has neither window priors nor the new window motor. Its shared multi-outlet forecast changed. It gave up 106 throws and added 105 runs versus H11 a. Out-dig alone went from 12 runs to 77. This explains why the within-build catch gain looks much larger than the 27 extra catches against frozen H11 a. H12 c also lost 14 catches on out-dig versus **H11 c** (−5.83 pp), with 18 fewer throws and 13 more runs. The five-point card gate above uses c against a.

On 21 paired starts, a carry goal became an intended reception. Those pairs alone contributed −0.162 EP per start to the overall difference. On 172 starts, a loose ball became an intended catch, worth +0.097 EP per start. On 65 the opposite happened (−0.041). Even intended receptions ended at a mean −0.974 EP with reads against −0.832 with routes alone. See [all outcomes](outcomes.csv), [paired intervals](paired.csv), [endpoint contributions](contributions.csv), [changes of ending](transitions.csv) and [targets](targets.csv).

### Movement and real footage

The live drill reached 1,277 of 1,920 openings. Only 14 were still on the original task, six unimpeded. Those six passed, four outs and one of each cross. **NO SAMPLE** for the other five routes under that filter. In d, the defence stayed live while the passer withheld release. **PASS** for each route there, 168/169 overall. With defenders far away in g, all 479 qualifying routes hit the window. One of 480 runs triggered avoidance. The slowest clean cut speed was effectively zero on all seven breaking routes.

| Route | Earliest / scheduled opening, s | d on time / eligible | g median brake, s | g minimum speed, median m/s | Live head round to catch, median s (n) | Owner footage brake / head to catch, s |
|---|---:|---:|---:|---:|---:|---|
| Slant | 3.220 / 3.690 | 24/24 | 0.429 | <0.001 | 3.795 (3) | No exact match |
| Go | 2.529 / 2.999 | 47/47 | None | — | 3.205 (222) | None / 1.6–3.5 |
| Out | 3.108 / 3.578 | 17/17 | 0.429 | <0.001 | 3.475 (105) | 0.5 / 1.1 |
| Dig | 4.033 / 4.503 | 16/17 | 0.621 | <0.001 | 2.777 (59) | 0.4 / 1.4 |
| Post | 4.039 / 4.509 | 17/17 | 0.606 | <0.001 | 3.631 (188) | No exact match |
| Curl | 3.598 / 4.068 | 10/10 | 0.589 | <0.001 | No catch | Comeback 0.4–0.6 / 1.0–2.2 |
| Long cross | 4.227 / 4.697 | 16/16 | 0.621 | <0.001 | 3.393 (162) | In 0.4 / 1.6 |
| Short cross | 3.237 / 3.707 | 21/21 | 0.377 | <0.001 | 3.283 (2) | In 0.4 / 1.6 |

The live break looks come earlier relative to the catch than in the clips. The 50° direction proxy can register before a full look back, and a delivered call or pass often supersedes the plant. The clean geometry requires stopping even on the shallower turns. The reel supplied no success-rate labels. [Individual runs](runners.csv), [motion](motion.csv), [eligibility](windows.csv), [motor schedules](schedule.csv).

[Full-speed control](shoulder.csv), 8.50 m/s at a forward gaze. After a second at 150° the same athlete held 8.50 (zero cost), at 165° he held 7.79 (8.33% loss), at 180° he held 7.08 (16.67% loss). The last two require 15° and 30° hip changes. No extra penalty was applied. The footage example averaged about 8.7 m/s looking back.

### Decoys on the real cards

Removing the last read's job shifted his initial mark's five-second endpoint by 8.14 m on average across 240 pairs. The mark travelled 25.50 m with the route and 25.87 without, change −0.37 m (95% interval −0.83 to +0.09). The other wide defender shifted 5.25 m. [Second-read pairs](decoy.csv) and [means](decoy_means.csv).

Two **first** reads were never targeted in live H12 c. The curl had zero targets on curl-post and the short cross had zero on cross-over, each on 240 starts. I also removed those routes individually with the passer held, keeping all players. The defenders ended 9.47 m away from their paired alternative positions on average, while covering 1.86 m **less** ground (−2.48 to −1.25). This measures a change in where they defended. It does not establish how much space that bought for a catch. [First-read pairs](first_decoy.csv) and [means](first_decoy_means.csv).

| Omitted job | Pairs | Mark path with route, m | Without, m | Endpoint difference, m |
|---|---:|---:|---:|---:|
| Curl | 60 | 25.05 | 25.27 | 7.04 |
| Short cross | 60 | 23.15 | 26.66 | 11.90 |

### Forecast

**FAIL** on bands in each drill. All overall errors are within ten percentage points. No completion label went into the pooled fit. [All bands](forecast.csv) include the small samples. [Diagnostics](diagnosis.csv) and [events](events.csv) separate pursuit, first hand and retention. The table below includes every evaluation band with at least 40 throws.

| Drill | Belief band | Throws | Forecast | Intended catch | Forecast − actual, pp |
|---|---:|---:|---:|---:|---:|
| Real c | All | 905 | 80.65% | 81.22% | −0.56 |
| Real c | 50–60 | 49 | 55.60% | 77.55% | **−21.96** |
| Real c | 60–70 | 66 | 65.18% | 80.30% | **−15.12** |
| Real c | 70–80 | 204 | 75.69% | 76.96% | −1.27 |
| Real c | 80–90 | 391 | 85.11% | 79.54% | +5.57 |
| Real c | 90–100 | 178 | 92.73% | 92.70% | +0.03 |
| Jog c | All | 480 | 88.75% | 96.67% | −7.92 |
| Jog c | 80–90 | 226 | 84.82% | 98.23% | **−13.41** |
| Jog c | 90–100 | 243 | 93.02% | 95.06% | −2.04 |
| Open 3v2 | All | 769 | 54.51% | 49.41% | +5.09 |
| Open 3v2 | 20–30 | 51 | 28.03% | 7.84% | **+20.18** |
| Open 3v2 | 40–50 | 126 | 41.56% | 37.30% | +4.25 |
| Open 3v2 | 50–60 | 221 | 55.45% | 45.70% | +9.75 |
| Open 3v2 | 60–70 | 228 | 66.37% | 68.42% | −2.05 |
| Open 3v2 | 70–80 | 94 | 72.56% | 67.02% | +5.54 |

In the low open band, estimated timely warning was 1.1%. Forty-nine of 51 tried, five touched first with a hand and four secured. Most misses occurred before hand contact. In the two low real bands, 91 of 115 reached the ball first by hand and all 91 secured. On jogging throws in the 80s, 224 of 226 got a hand there first and 222 secured. One response rate alone cannot explain those differences. Open uses the historical CX_LIVE fixture, which can still assign routes without shared windows.

### Regression checks

All listed regression gates **PASS**. [Details and paired intervals](regression.csv). The same count in the jogging drill includes 14 changed endings. The open and PL2 multi-outlet searches use the new fitted response law. No other drill outside the block moved five points.

| Fixture and metric | Starts | Frozen H11 | H12 |
|---|---:|---:|---:|
| Jog c intended | 480 | 464 | 464 |
| Open intended / team | 960 | 378 / 409 | 380 / 416 |
| PL1 intended | 288 | 265 | 265 |
| Standing intended | 960 | 935 | 935 |
| PL2 intended / team | 288 | 232 / 234 | 239 / 240 |
| T2 tackles | 360 | 332 | 332 |
| TL1 tackles | 336 | 165 | 165 |
| TL2S tackles | 336 | 242 | 242 |
| Solo goals | 400 | 400 | 400 |

[Process CPU medians](cpu.csv) on the same host for 20 simulated seconds. Base fixture 6.781 s to 6.714 s (0.990×). Front fixture 14.948 s to 14.446 s (0.966×). Both below 1.25×. Each trial had 1,540 decisions. Linux Release passed 12/12 locally without Python bindings. The physical literal scan passed, 327 sourced parameters. The new workflow and reporting utilities sit outside the Python simulator.

## Proposals for review

1. Review the 21 lost carry goals, especially out-dig, with the passer's estimate of the rusher and deep man. Keep the routes-only policy comparison fixed as well as the current same-build control.
2. Test whether a receiver who can recover from a late window needs a different first-hand model from a man chasing with no warning. Use new training starts and retain the current low-band results as holdout evidence.
3. Compare exact stop-and-pivot cuts to feasible rounded shallow cuts and measure a sustained look separately from first entry into the central cone. Use the footage only for technique.
