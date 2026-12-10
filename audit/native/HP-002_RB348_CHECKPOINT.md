# RB-3.48 checkpoint

## OWNER BRIEFING

1. Native has an opt-in handoff read, a run-by support choice and a screen choice after a completed exchange.
2. The carrier can compare giving to a teammate running past him with keeping the ball. The Playmaking menu owns both choices.
3. The full-match sample and replay checks are in progress.
4. The measured stride and screen-contact gates depend on the sample.
5. Review the sample and its references before running the league or tactics lab.

Base `78e57427ed80037f6058e281e3b16f08a5ac3833`. The new configuration is `FINAL3_K10_RH`. It adds only `read_handoff` to `FINAL3_K10`. CPython 3.13.5, 10 ft Keeper workbook. The default remains `FINAL3_K10`.

## Model

- The carrier projects the runner from his perceived track with the existing Instinct and Anticipation forecast. The projected receiver has to be within the sum of their arm reaches when the RB-3.17 motor window ends. This planning check leaves the engine's usual physical contact tolerance intact. Runner speed must be at least 50% of his nominal team-scouted top speed, the relative component along his run at least 25%, and the forward component positive. The runner can already be alongside the carrier as long as he is pulling past him at the exchange. Scouting data is scoped to perceived teammates. An unknown teammate top speed uses the existing typical-athlete estimate. The existing freeze, own-zone and two-second no-hand-back restrictions still apply. Legacy handoff values and pressure eligibility are disabled for this menu.
- The conflict defender has the earliest estimated arrival at the carrier's exchange position or the runner's continuation, using the start, nearest point and end of that continuation. The signed velocity projections toward those two routes determine assignment. No positive directional commitment leaves the defender in both forecasts. When one route is assigned, both continuations start at the mean of their existing unmarked carry values. Only the assigned route pays the free-run value it loses with that defender included. An assignment that changes neither continuation's free run can leave a tie. The runner uses the projected exchange spot and incoming speed. Route timing starts from the individual's component of velocity along the route. The carry valuation, scoring conversion and menu error width `0.75 × (1 − Playmaking)` are reused. When there are multiple give candidates, the single keep entry is paired with the highest unperturbed give value.
- An attacking teammate behind the carrier can propose a support run if his own speed puts the exchange within reach in the motor window plus one second. The forecast checks the time to get there and build stride speed. The route crosses alongside the carrier away from his nearest perceived defender, on a line offset by half of the combined reach, and continues downfield. The support menu uses the forecast give value. The action uses the existing support motor command.
- For two seconds after a completed read give, the passer can use his own exchange memory to offer a screen while he still believes the receiver has the ball. The nearest qualifying pursuer by estimated time to the carrier replaces the ordinary block target, at the ordinary support-block value of 1.3. The same block motor, contact law and sustained push model apply. The passer cannot offer a run back for an immediate return exchange.
- During the scripted portion of JET, the attacking side continues to use its authored choices. JET handoffs use the existing exchange and are identified separately in telemetry.

## Evidence

`read_handoff_decision` logs eligible runners, paired values, believed defender assignments and the option selected. `handoff_start` logs the actual receiver speed share, forward speed and relative speed along his run, as well as the selected read and scripted flag. The physical stride measurement is taken at the start of the command. The carrier qualifies a runner from his prediction for the end of the transfer window. `read_handoff_support` logs chosen run-bys and screen offers, including the issued command and admission result. Fouls and block engagements link to the screen intent ID.

Run the reproducible sample from the repository root with CPython 3.13.5.

```sh
python3.13 -m audit.native.soak.run --game ga-s01 --game ga-s02 play FINAL3_K10_RH one 0 1
for lane in 0 1 2 3
do
    python3.13 -m audit.native.soak.run --game ga-s01 --game ga-s02 play FINAL3_K10_RH four "$lane" 4
done
python3.13 -m audit.native.rh48.evidence one four
```

The soak workflow accepts `FINAL3_K10_RH`. The median-team lab also accepts `python3.13 -m audit.native.lab43.run OUT --config FINAL3_K10_RH` and includes the same read and exchange events in its drive records.
