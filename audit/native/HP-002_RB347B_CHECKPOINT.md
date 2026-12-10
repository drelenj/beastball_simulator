# RB-3.47b checkpoint

## OWNER BRIEFING

1. Recorded all 210 V1 training games and fitted outcome odds for passes, handoffs and contact. Refit the field-position value table from the same games.
2. Native can use those pinned artifacts to price carrier decisions from each athlete’s beliefs. The old configurations retain their existing values.
3. The V2 league evaluation remains unrun. The held-out handoff sample contains only successful exchanges, so it cannot validate the odds of a failed exchange.
4. The held-out pass fit missed the three-percentage-point limit in 12 deciles. The fitted one-defender scenario also fell below the old certain-tackle benchmark when fumble and strip risk were included.
5. Review the missed deciles and the fitted contact scenario alongside the replay evidence before deciding how to evaluate V2.

Base `12f0ec74ff2464ce36d2d63194ecfbbed410df34`. CPython 3.13.5. The local outcome fitter uses NumPy 2.2.4 and SciPy 1.15.3 with one BLAS thread. Only the V2 configurations load the new models. V1 and V1SL keep their probability rules and value table, and FINAL3_K10 keeps its existing config.

## Outcome witnesses

`--value-moments` records the chosen carrier option’s belief features at admission. It joins decisions to event IDs in the completed match without adding or changing engine events. A specialist’s subsequent pass setup may refine the offered line. The model learns outcomes of the executed policy against the information and aim available in the carrier menu.

- A pass starts at a committed release. A target catch, other teammate catch or opponent interception is recorded when it precedes an unsecured touch or grounded recovery. A loose phase followed by secure control is classified by the recovering team. A pass ending at the boundary is recorded separately. Restarts do not have a carrier-menu forecast.
- A handoff follows its committed completion or fumble to the next secure control. A stoppage without one is retained as unresolved.
- A carrier contact episode combines opposing collisions, hit-stick contact and wraps. A 300 ms gap closes it when no wrap remains. Tackle counts, strips and fumbles classify the end. A surviving carrier can leave the episode through a legal exchange or shot. The engine emits the forced loose release before the committed strip at the same timestamp. The observer joins both events to distinguish strips from other forced releases. A wind-up strip note alone carries no outcome.
- The raw records preserve rows without a carrier forecast and rows that end without an outcome in the requested classes. The fits exclude these and count them. Catching knowledge comes from the view’s teammate Catching estimates and the passer's own skill. The passer knows his own throwing skill. Teammate throwing is unavailable in this view and uses the fixed 0.70 prior.
- The pass fit distinguishes the height of the aimed catch from the estimated release height. Release height comes from the same own-body calculation as the low-arc lane forecast, 0.62 times body height. The fitter reconstructs that feature for earlier training records from the recorded workbook and passer ID, after checking the workbook digest. New records log it directly from the athlete’s view.

## Fit and policy

The pass and handoff models use multinomial logistic regression, with standardized inputs and fixed hinge terms at zero or small lane margins, short pass range, pressure distance and excess handoff reach. Each outcome probability is its exponentiated linear score divided by the sum across outcomes. The contact model uses a binary logistic survival forecast. A conditional multinomial model divides contact losses into tackles, fumbles and strips. Each of those probabilities is multiplied by the probability of a contact loss. Every class has a half-count intercept prior, with L2 penalty 2 on standardized slopes. Failed optimization stops the fit. The artifact records the exact feature order, normalization, coefficients and training counts.

Seeds 1–5 train the models across 205 games. Seeds 6–10 are the five held-out Garvian–Ala games because the random league pairs use seeds 1 and 2. The policy-value table uses all 210 V1 games with the unchanged binning, statistics and back-off rules. It has a separate SHA-256 pin. Calibration uses equal-count prediction deciles and the mean sum of squared class errors for the multiclass Brier score. Interceptions and direct completions exclude loose-ball recoveries. The historical box ledger can credit the next player to secure a released pass, including after a loose phase, so its interception and completion totals use a different definition.

V2 values a target catch at the projected target spot and a teammate catch at the nearest perceived alternate teammate’s projected spot to the offered aim. It values an interception at the projected interception point and out of bounds at the first field edge along the offered release ray. Loose outcomes credit the team forecast to secure the ball. Contact survival weights own continuation, tackles add one to the tackle count, strips transfer possession value and contact fumbles use the existing recovery estimate. The geometric probability of making contact is unchanged. The same league artifacts are loaded for all athletes, and the menu error remains `0.75 × (1 − rating)`.

## Evidence and reproduction

- [210-game V1 training run with corrected contact attribution](https://github.com/drelenj/beastball_simulator/actions/runs/48547184806)
- [Deterministic refit run](https://github.com/drelenj/beastball_simulator/actions/runs/48551854642)
- [Verified training archive, 210 finished, 0 failed, 0 missing](https://github.com/drelenj/beastball_simulator/tree/25befd3d3d99e087162bc3ffb4eccd96481469fe/audit/native/value/soak)
- [V2 reference and lane verification run](https://github.com/drelenj/beastball_simulator/actions/runs/48558398196)
- Extract covered games, run `python3.13 -m audit.native.value.fit --full-schedule --config FINAL3_K10_V1 <games> <table.json>` and `python3.13 -m audit.native.value.calibration fit <games> <output-dir>`.
- To probe in-use predictions for chosen games, run the selected soak games with `--value-moments`, then `python3.13 -m audit.native.value.calibration probe <games> <output-dir>`.

## Calibration and fingerprints

| Outcome | Training n | Holdout n | V1 multiclass Brier | Fitted multiclass Brier |
| --- | ---: | ---: | ---: | ---: |
| Pass | 73,808 | 1,765 | 1.031013 | 0.692123 |
| Handoff | 28,174 | 769 | 0.005642 | 0.000000194 |
| Contact | 96,089 | 2,438 | 0.613936 | 0.552309 |

Two interception, six target-catch and four any-teammate completion deciles missed the limit. The largest gap was 10.53 percentage points for the top target-catch decile, with 62.35% predicted and 72.88% observed. No handoff decile missed. The training set contained five labeled handoff failures. The conditional contact model used 45,482 losses, including 37,263 tackles, 4,296 fumbles and 3,923 strips. The full calibration and coefficient summary include denominators and all excluded rows. [Deciles and coefficient summary](value/rb347b/calibration.md) · [Machine-readable calibration](value/rb347b/calibration.json) · [Full coefficient artifact](value/outcome_models.json)

| Artifact | SHA-256 |
| --- | --- |
| Historical V1 field-position table | `88725071f1345dd74a6eb7c6e2ed9d1a744e47eec39291e247bcb26caa8b89c4` |
| V2 policy-iteration field-position table | `9718b50f3cf7a598b6377c598dc50d5b95250ab23a227d6a4c629418b8c7b5c9` |
| V2 outcome models | `6b35444a239c704d2f878d1d311c7378bb01cf56d17ce635ca006816b7ce3894` |

The V2 field table covers 332,350 moments in 210 games, with 333 full-resolution cells and 170, 86 and 34 cells at the three back-off levels. Both fits and the calibration report reproduced byte for byte. [Cell counts, samples and SE ranges](value/rb347b/field-table-fit.txt) · [Deterministic fit output](value/rb347b/determinism.txt)

## Gates

| Gate | Result | Evidence |
| --- | --- | --- |
| a) Full suite `pytest b1 native` | PASS | 1,033 tests and 23 subtests passed, CPython 3.13.5 |
| b) Legacy rows and FINAL3_K10 unchanged | PASS | Six legacy rows exact. Instrumented FINAL3_K10 70–105 reproduced the pinned trace and state |
| c) Outcome records leave traces and states unchanged | PASS | Instrumented V1 seed 1 reproduced 39–74 and both pins. The observer also passed the instrumented FINAL3 preflight |
| d) Fitter deterministic | PASS | Outcome models, field table and calibration report reproduced byte for byte |
| e) Held-out calibration | FAIL | 12 pass deciles missed the three-percentage-point threshold |
| f) RB-3.47a scenarios | PASS on inherited fixtures. Supplemental fitted contact check missed the old bound | Open carry beat a lateral pass and retain using the fitted artifacts at 1.00 and 0.70. Equal-pressure retain beat handoff. The one-defender fitted value was 0.241501, compared with 0.286954 for certain tackle and 0.312441 without contact |
| g) One versus four lanes, V2SL two-game soak | PASS | Garvian–Ala seeds 1 and 2 matched scores, traces, states and config digests. The one-lane games recorded outcome telemetry |

Gate files. [Full suite](value/rb347b/pytest.txt) · [Six legacy hashes](value/rb347b/legacy.txt) · [FINAL3 telemetry preflight](value/rb347b/final3-observer-preflight.txt) · [Corrected V1 telemetry](value/rb347b/v1-observer-pilot.json) · [Fitted-artifact scenario values](value/rb347b/fitted-scenarios.txt)

| Work | Status |
| --- | --- |
| Outcome telemetry | DESIGN COMPLETE / IMPLEMENTED / TESTED in unit scenarios, full-game identity and the training run |
| Logistic outcome and field-position fits | DESIGN COMPLETE / IMPLEMENTED / TESTED on 210 records, with the held-out gate failure above |
| V2 consumption | DESIGN COMPLETE / IMPLEMENTED / TESTED in scenarios and reference games |
| Calibration probe | DESIGN COMPLETE / IMPLEMENTED / TESTED in fixtures and two V2SL games |

## V2 full-match references

Garvian Guardians (A) vs Ala Apex (B), seed 1, CPython 3.13.5.

**FINAL3_K10_V2** scored 160–204.

- Trace `8c9e981febe0401cd39002c56d684c913784b8c966692c06cb800f75041e3ca0`
- State `a1c578aa4ad5a81c01da1e28e2d85d39650f8b26acfc0384cc4a0d15d4226788`
- Config `c1c5040a2d55f7813219c16d6afb75a6bb484588e60943e4384185fea360538c`

**FINAL3_K10_V2SL** scored 109–198.

- Trace `c3834eea4fb86a68404451219ac986441b754c7cbb72279f1a255c804754581a`
- State `81e214d35712251cebd2cb91c3a213d943879c811238c32f44e784e1a5053997`
- Config `2bc4d4378651319f4a649e8756bc9672f90c1bf515dec8dd66ab5b470a0951c0`

The in-use calibration probe on the two V2SL games recorded the counts and multiclass Brier scores below. These games are replay and telemetry checks. The held-out gate is reported above.

| Outcome | n | In-use Brier |
| --- | ---: | ---: |
| contact | 1,014 | 0.514328838 |
| handoff | 586 | 0.000143581 |
| pass | 488 | 0.797896066 |

[Raw replay records and identities](https://github.com/drelenj/beastball_simulator/tree/8b3aa1b835554aafc21dc4dc820183858bcccc05/audit/native/value/rb347b/replays) · [Exact replay comparisons](value/rb347b/replays.txt) · [In-use calibration deciles](value/rb347b/probe.json)
