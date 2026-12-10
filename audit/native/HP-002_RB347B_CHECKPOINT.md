# RB-3.47b checkpoint

## OWNER BRIEFING

1. Carrier-outcome telemetry, the logistic fitter and the optional V2 policy are implemented.
2. Native can pair a carrier’s belief-based forecast with the committed play outcome. V2 can use pinned outcome models and field-position values when their artifacts are installed.
3. Training, held-out calibration and the two-game V2 replay gates are in progress.
4. V2 references depend on the completed V1 training archive and the fitted artifacts.
5. Review the held-out calibration and exact references before the lead’s evaluation soak.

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
- Extract covered games, run `python3.13 -m audit.native.value.fit --full-schedule --config FINAL3_K10_V1 <games> <table.json>` and `python3.13 -m audit.native.value.calibration fit <games> <output-dir>`.
- To probe in-use predictions for chosen games, run the selected soak games with `--value-moments`, then `python3.13 -m audit.native.value.calibration probe <games> <output-dir>`.

| Work | Status |
| --- | --- |
| Outcome telemetry | DESIGN COMPLETE / IMPLEMENTED / TESTED in unit scenarios and training preflight |
| Logistic outcome and field-position fits | DESIGN COMPLETE / IMPLEMENTED / TESTED in fixtures, full fit pending |
| V2 consumption | DESIGN COMPLETE / IMPLEMENTED / TESTED in fixtures, full-match checks pending |
| Calibration probe | DESIGN COMPLETE / IMPLEMENTED / TESTED in fixtures, full-game sample pending |
