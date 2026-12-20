# OWNER BRIEFING

1. **Accomplished.** IMPLEMENTED and TESTED a loose-ball refit, reciprocal avoidance, a two-wrist interception correction, and four small-sided exercises. Reproduced all 420 starting CX-6L play records.
2. **What the engine can do now.** Run the live passer, receiver, carrier and defenders in isolation. Sixty viewer clips preserve gaze, body facing, plans and decisions. The 420-play test still lets the offence choose any action.
3. **Unproven.** None of the passing, tackling or body performance gates passed. The fitted passer completed 54 of 107 unopposed throws. In full play there were just two throws to teammates. Neither intended receiver was within reach.
4. **Blocking.** The behavioural gates remain open. No rule, severity threshold, rating or skill limit was adjusted to pass a test. The minimal play judge cannot provide observed points for later possessions.
5. **Recommended action.** Review the paired choices, misses and clips with the lead. Keep the existing targets while isolating receiver motion and the approach to a tackle. Owner acceptance remains with DreLen.

## Gate record

|Gate|Evidence|Result|
|---|---|---|
|PL1 ≥90% completion|54/107, 50.47%, one no-release start|MISS|
|PL2 ≥90% intended reachable|158/202, 78.22%|MISS|
|D10 ≥80% intended reachable|0/2, one other teammate caught the ball|MISS|
|TL1 80–92% at even 0.7|23/56 committed trials, 41.07%|MISS|
|TL1 monotone by Tackling minus Evasion|For example, 10/20 at −0.5 and 11/32 at −0.4|MISS|
|Median body ≥90% of reachable|823/1,311, 62.78%|MISS|
|Expanded D3 within two SE|5/7, goal and tackle outside|MISS|
|D2 information boundary|160,360 mirrored evaluations in the core proof. Same assertions active on every rung and all ten live batches|PASS|
|D10 termination and viewer checks|420/420 ends. 12 clips per rung plus 12 D10, all checked. D10 compares 3,761 embedded decisions with separate ledgers|PASS|
|P1, K1, M1–M7|4,704 P1 trials. Perfect-belief, perfect-technique window entry 2,725/2,751. Motor assertions and existing report gate passed|PASS|
|Python and standards|1,830 passed, 23 subtests, one warning. 304 sourced parameters, clean literal scan. Python engine and reference records untouched|PASS|
|Local Linux|Seven non-decision CTests and the full decision executable with report.py --gate passed. The 42-play proof had zero pass observations|PASS|
|Linux/Windows comparison, sanitizers and CI|See the CX foundation run attached to the checkpoint commit. Local results alone cannot establish these|External checks|

## Loose play first

[Event ledger](decisions/cx6m/loose_L_events.csv) · [zones before](decisions/cx6m/loose_L_zones.csv) · [zones after](decisions/cx6m/loose_M_zones.csv) · [fit and lab methods](decisions/cx6m/METHODS.md)

Each value is from the throwing team's perspective. The observation window ends with the CX play. Net adds a separately identified model estimate of continuation. The old column is the endpoint for the nearest side, evaluated at the observed spot. It is not a claim that the athlete knew the outcome.

|CX-6L origin|Nearest|Events|Old EP|Scored in play|Estimated continuation|Net|Fit|
|---|---|---:|---:|---:|---:|---:|---:|
|Pass|Own|41|0.702|0.195|−0.751|−0.556|−0.566|
|Pass|Opponent|9|−0.630|0|−0.637|−0.637|−0.647|
|Shot|Own|6|0.845|1.667|−0.670|0.997|0.997|
|Shot|Opponent|119|−0.466|0.387|−0.636|−0.250|−0.250|
|Strip|Own|13|0.842|0|−0.595|−0.595|−0.566|

The 188 events came from 185 plays. Leaving each play out, mean absolute error against this net estimate was 0.707 EP, versus 0.898 at the old endpoints. On the new policy's 158 events it was **0.968 fitted vs 0.904 old**. That sample contains 144 shot rebounds, 13 strips and just one loose pass. The table cannot establish a league-wide realised value or a stable estimate for rare own-nearest rebounds. It is frozen for this experiment.

[PL1 paired control](decisions/cx6m/choices_PL1.csv) holds motor code and starts constant. Among 107 paired throws 106 changed an aim, release time, speed or arrival forecast. Median time from decision to intended arrival fell from 2.445 to 1.729 s, median launch speed from 42.82 to 31.18 m/s. Completion went from 29/108 to 54/107. The [ladder tables](decisions/cx6m/LADDERS.md) separate stationary, led and timed routes and include every rating gap and miss category.

## Full play

|420 plays|CX-6L|CX-6M|
|---|---:|---:|
|Passes / team completions / intended reachable|51 / 1 / 0|2 / 1 / 0|
|Carry spells / tackles / strips|299 / 30 / 12|292 / 34 / 13|
|Tackles per carry|0.1003|0.1164|
|Spells with a commitment / without subsequent tackle among those|120 / 106|130 / 112|
|Shots / goals|291 / 69|323 / 86|
|Direct / high / bounce|221 / 0 / 70|254 / 0 / 69|
|Hand / body saves|98 / 79|113 / 83|
|Save rate|60.82%|60.68%|
|Dives / lunges per play|1.593 / 0.069|1.369 / 0.095|
|Opponent flagrant / teammate head incidents|291 / 911|328 / 851|

This comparison changes the table, wrist solver and avoidance together. [Receiver records](decisions/cx6m/receivers.csv) show warnings 253 and 190 ms before release. In play 88 A:00 caught the ball intended for A:04. In 349 it hit the ground. The receiver path oracle gaps were 11.56 and 2.95 m. There is no sample of an intended D10 catch. In TL2, 35 of 62 committed trials ended in credited tackles, with 15 concurrent commitments.

[Head episodes by movement and state](decisions/cx6m/states.csv) include 310 opponent flagrants and 786 teammate episodes during avoidance. Among those, 187 and 263 respectively involved a prone body. All impulses count, with unchanged detection. The severity curves are descriptive only. [K1](decisions/cx6m/by_family.csv) saves were 260/350 hard, 78/147 lob, 222/413 bounce. No tuning of save rate, shot type or dives.

|Expanded D3|n|Believed %|Observed %|SE in percentage points|Result|
|---|---:|---:|---:|---:|---|
|Team catch|2|57.56|50.00|34.90|PASS|
|Intercept|2|3.88|0|13.64|PASS|
|Drop|2|38.57|50.00|34.34|PASS|
|Boundary|2|0|0|0|PASS|
|Shot goal|323|32.22|26.63|2.44|MISS|
|Tackle|292|8.29|11.64|1.60|MISS|
|Strip|292|4.28|4.45|1.18|PASS|

The first four rows have only two trials each. The existing 42-play software check and this [expanded D3 table](decisions/cx6m/D3.csv) use different sample sizes. A green build does not close the expanded gate.

## Engineering evidence

The first Linux CI run reproduced the new decision signature but failed the standards regeneration check. The ORCA discretisation settings were below the start of the generated coefficients. Moving both settings above the marker preserves their numeric values and the fitted section. Both the generator check and the standards scan then passed locally. Run 50667354104 reproduced Linux and Windows signatures and passed parity. Its sanitizer job exhausted 25 minutes during cx_tackle. The next run allows 40 minutes for the same sanitizer suite.


- The avoidance solver uses reciprocal velocity obstacles for joint constraints, with a shared correction for teammates and full responsibility against opponents. All 16 mirrored crossing cases retain the observed, hidden and deliberate-contact distinctions. [A1](decisions/cx6m/A1.csv)
- On [108 identical launches](decisions/cx6m/forearms.csv) originally selected for wrist-only forearm losses, L secured 11 and M secured 19. Forearm-first fell from 56 to 41. The rolling body grid and the locked FH control are distinct. All 12,600 locked FH trials reproduced. The new grid gave 1,618/1,800 FH at 0.7, report only.
- The full P1 rerun exposed an underground optical height in the pre-release warning check. Bound only the believed height to the ball radius as in the existing interception solver. The physical solver still rejects invalid states. Rechecked both passing ladders and both body datasets. D10 seed 81 also exposed missing observer credit for a strip preceding any throw. The loose ledger now starts credit at that last offensive touch. Play adjudication is unchanged.
- [Signature changes](decisions/cx6m/signature_changes.csv) records every changed decision digest against 9d1605b6. 22 of 64 rows were unchanged. D10 fast vs exact agreed on 61,042 of 61,046 choices, maximum gap 1.11×10⁻¹⁶ EP. [Decision comparisons](decisions/cx6m/comparison.csv)
- [D10 clips](decisions/cx6m/replays) include both passes. [Scan](decisions/cx6m/scan_cx6m.csv) and [replay checks](decisions/cx6m/replay_check.csv) cover each clip. All 60 recordings are plain JSON. [Evidence index](decisions/cx6m)

## Proposals for review

1. Replay the same PL throws with the runner holding the original job, then with the warned response. Compare the reachable share before revising catch capacity.
2. Replay the 20 even-rating approach misses with the same paths and measured engagement time. Distinguish losing the carrier before contact from losing a grip.
3. Obtain more loose-pass transitions with controlled starting zones and longer possession follow-through. Keep rebound and field samples separate and check out-of-sample error before replacing the experimental fit.
