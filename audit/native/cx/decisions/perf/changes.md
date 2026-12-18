# CX-6P decision evidence changes

The comparison base is 8b8f2c4e. Counts compare CSV records in order. D10 events can shift when an earlier choice changes the subsequent evidence. The signature digest covers each table’s canonical values.

| Table | Rows changed / new total | Changed fields | Cause |
|---|---:|---|---|
| boundary | 2 / 17 | top_speed_mps (2) | Interpolated launch paths, direction vectors and corrected aim residuals. D1 checks feasibility again with the stepped motor. |
| quality | 0 / 7 | none | Same named stream, same AR(1) law. |
| forecast | 3 / 3 | free_error (3), free_sd (3) | Tabulated exponential and growth arithmetic change the mixture projections. |
| direction | 4 / 4 | continue (4), pursue (4), mark (4), zone (4), loose (4), dx (2), dy (2) | Closed-form travel and flight-table future ball positions change residuals. |
| gaze | 0 / 4 | none | The same gaze targets pass the D6 mirror checks. |
| exchanges | 24 / 24 | give_ep (16), carry_ep (24) | Tackle refit and action priors change continuation values. |
| meet | 10 / 360 | p_failure (10) | Changed continuation prices and race geometry feed the give decision. |
| duels | 75 / 1280 | subagent (41), move (48), brace (29), down (4), chosen_family (27) | The new tackle curve, grip timing and mutually exclusive rip and drive priors change contact prices and the selected response. |
| plays | 34 / 42 | ms (1), x (33), y (33), decisions (10), blocks (22), signals (14) | Fast aim reconstruction changes launch requests by small amounts. Subsequent motor steps and deliveries use the real physics. |
| predictions | 54 / 60 | ms (1), p (54) | Table path, race and contact changes affect option prices and the timings sampled in D10. |
| replay | 1376 / 1376 | p_catch (1376), p_intercept (928), p_drop (1376), p_boundary (224) | Interpolated launch solutions and updated marginal prices. The original 32 observation seeds per path are retained. |
| collision | 360 / 360 | p (360) | Action and acquisition priors and conditional tackle surface replace the 18-row marginal fit. |
| conditional | 774 / 774 | new | Prescribed first-touch lane forecasts and independent observations. |
| imposed | 360 / 360 | new | Fixed wrap/reach comparison separate from the action mixture. |
| pairs | 17726 / 17726 | new | Paired same-evidence comparisons including D2 checks. |
| interpolation | 6 / 6 | new | Out-of-grid-knot and race residual probes. |
