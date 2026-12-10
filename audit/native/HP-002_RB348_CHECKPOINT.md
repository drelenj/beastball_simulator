# RB-3.48 checkpoint

## OWNER BRIEFING

1. Native has an opt-in handoff read, a run-by support choice and a screen choice after a completed exchange.
2. The carrier can compare giving to a teammate running past him with keeping the ball. The Playmaking menu owns both choices.
3. League-wide behavior remains unmeasured. The sample covers two Garvian–Ala games.
4. The match sample recorded no handoff starts, so the stride target was unexercised. The sample recorded no screen engagements, so the contact gate has no live engagement evidence.
5. Review the sample and its pinned reference before deciding how to run the league or tactics lab.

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

The controlled motor probe `python3.13 -m audit.native.rh48.motor_probe` submitted a read give at 18 m/s forward and 13 m/s relative to the giver, completed the handoff and engaged a lawful sustained screen. This probe starts from an authored live state and is separate from the two-match sample. [Motor events](rh48/motor-probe.txt)

At Playmaking 1.0, the controlled menu chose give at 11.0 versus keep at −2.0 when the defender closed on the carrier. It chose keep at 11.0 versus give at 2.3 when the defender widened to the runner. [Controlled menu values](rh48/controlled-reads.txt)

## Gate results

| Gate | Result | Evidence |
| --- | --- | --- |
| a) Full suite `pytest b1 native` | PASS | 1019 passed, 23 subtests passed in 1318.14s (0:21:58) |
| b) Six legacy rows and FINAL3_K10 | PASS | All six rows match. Garvian–Ala seed 1 reproduced 70–105 and the pinned trace, state and config digest. |
| c) Rating-1.0 scenarios | PASS | Nine dedicated tests cover standing pressure, stride, both defender commitments, no hand-back, run-by, the screen, keeper custody, movement timing and the alongside runner. The scripted JET witness also matched in the selected drive. |
| d) Two-game sample and all-start stride target | UNEXERCISED | There were no eligible reads or handoff starts. The stride share and give/keep split are undefined. |
| e) One versus four lanes | PASS | Both games reproduced the score, config, trace and state hashes and every read-handoff telemetry event. |
| f) Screen legality | Zero fouls, contact unexercised | 0 screen-attributed fouls in 0 admitted screen intents and 0 engagements. |

[Suite output](rh48/pytest.txt) · [Six legacy rows](rh48/legacy.txt) · [FINAL3_K10 preflight](rh48/final3-preflight.txt) · [Scripted JET check](rh48/jet.txt)

## Two-game sample

| Game | Score A–B | Starts | Completed | Starts in stride | Run-by choices | Give | Keep | Other | Screens offered / admitted / engaged | Screen fouls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| ga-s01 | 107–78 | 0 | 0 | 0 | 173 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ga-s02 | 57–90 | 0 | 0 | 0 | 160 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |

The four team-games averaged **0 handoff starts**, **0 completed handoffs** and **83.25 run-by choices**. Of the 333 run-by choices, 330 issued accepted support commands and three issued accepted positioning commands. The stride measure uses at least 50% of the receiver’s top speed, positive forward speed and a relative component along the run of at least 25% of top speed. The belief check forecasts those conditions for the exchange window. [Sample JSON](rh48/sample.json) · [One-lane raw records](rh48/one/games) · [Four-lane raw records](rh48/four/games)

## Reference and delivery

Garvian Guardians (A) vs Ala Apex (B), seed 1, `FINAL3_K10_RH` scored **107–78**.

- Trace `9bcfb481c39f4a4dde401d26291d0f2c1dc24f8a6e9f961e57eb3fbd02241106`
- State `c1840d791ba60bd60735f439292180ecfbc9ee79966a7b310d569fc80076e11c`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`

RB-3.48 is **DESIGN COMPLETE / IMPLEMENTED / TESTED**, with the individual gate results above.
