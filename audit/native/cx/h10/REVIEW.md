# OWNER BRIEFING

1. **TESTED** the two lead changes on the original and follow-up banks.
2. The second man can leave a called ball and return to it on later evidence. His alternatives now include an outlet run and shielding the expected catch.
3. The drill cannot prove a benefit to team possession from yielding. A catch by the wrong man ends the drill too.
4. The biggest forecasting error was counting hands that never arrived. See [checkpoint](CHECKPOINT.md) for the independent gates.
5. Judge possession as well as intended catches before extending priority.

## Reproduction

All columns use the same starts within a row. [Raw counts](reproduction.csv) and [launch bank run](https://github.com/drelenj/beastball_simulator/actions/runs/51610630852) compare H9 af099169 with lead e1dda6a37 plus read-only observation 037f9074.

| Measure | H9 | Lead |
|---|---:|---:|
| PL1 target / 288 starting 920000 |267|267|
| PL1 target / 288 starting 1120000 |261|261|
| TL1 tackles / 336 starting 920000 |230|179|
| TL1 tackles / 336 starting 1020000 |218|161|
| TL1 goals / 672 |215|299|
| TL2S tackles / 336 starting 1700000 |251|240|
| Open target / 202 throws starting 1020000 |89|103|
| Open target / 201 throws starting 2520000 |78|96|
| Open team / 403 throws |216|232|
| PL2 target / 288 starts (284 throws) |210|233|

The lead review cites 252 for H9 TL2S. H9's final workflow adds 3,000,000 to 1700000, while its first bank and this matched rerun at 1700000 give 251. The lead's own 240 at 1700000 reproduces. One other discrepancy remains. Counting loose balls with path.first equal to none gives H9 106 and lead 104, against the review's 107 and 104. I did not reconcile the one additional H9 ball. H9 also had one defensive body first touch, which I excluded from untouched.

A changed the carrier's continuation in the absence of an outlet. In TL1 the change goes with 84 additional goals, with no new tackling physics. B changed reception. All 403 open and 284 PL2 passes matched in release position, velocity and spin across the two builds. Thus the PL2 rise of 8.0 points occurs after release. The [base CI](https://github.com/drelenj/beastball_simulator/actions/runs/51610080665) passed on Linux and Windows.

## Attacking B

The original priority used own board words, same team and a live expiry, then looked for the subject in active tracks. It used the observer's ball and motion estimates. No target command or future result was read. Three issues remained.

* Looking up each name independently could keep an earlier addressee alive after a switch. Search now takes the latest understood friendly pass announcement before checking the subject.
* Leaving a likely catch removed Catch but left Swat available. In the 403 throws, on 2,387 backup decisions with a ball track, another man's live word, no own word and no catch option, the backup chose 876 swats, 778 runs, 156 blocks and 577 stays. These are choices, not touches. With the receiver repair alone the corresponding 2,286 decisions produced 0 swats, 1,973 runs, 116 blocks and 197 stays. A run earns value for an available outlet after control and loses value for crowding the catch. Blocks need to be timely against a threat to that receiver.
* A free flight had been worth possession on leaving it. It now starts loose. Without a word another runner moving into the flight can raise that continuation only where his projected margin beats the observer's, with no removal of a catch. The backup heard a word at some point on 402/403 flights. Evidence for categorical priority in silence is inadequate. Simultaneous active Meet frames occurred in 238/403 plays on the lead build and 169/403 on the receiver-only build. Team catches fell 232 to 228 despite target catches rising 199 to 203. No claim of a net benefit.

The mirrored fixtures in human_menus cover an unknown name, priority, running availability, a displaced target restoring and selecting Catch, supersession and no word. All changes use delivered information. The existing hidden-world checks run alongside the live choices. No drill override was added.

## Same-flight forecast audit

The [403 rows](diagnosis.csv) match the selected receiver and released belief to the pass decision. The columns are diagnostics of dependent events. They do not form independent empirical factors. A throw is counted once, including one that offers two legs.

| Stage | Lead forecast, mean | Observed on those 403 releases |
|---|---:|---|
| Warning |58.5%|245 by release, 60.8%|
| Response |97.4%|379 selected Catch after release, 343 had Catch at sampled closest approach|
| Entry along flight |91.9% depth, 86.6% lateral|362 had nonnegative full-path spare time in the reach probe. Four actual catches outside that approximation|
| Height |95.7%|368 within standing reach plus leap at recorded closest workspace, 370 including the capture radius. This is a path-dependent check, not an isolated launch error|
| Palm presentation |99.2% nominal alignment|206 first touches by intended hands, 204 of those set. 340 set across all throws|
| Grip conditional on hand touch |99.1% on those 206|199/206 secured|
| Survive defender |97.0%|401/403 avoided defender first touch. Both defender first touches were body, neither hand|
| Intended control |84.4%|199/403, 49.4%|

Body contact with a defender after release involved the intended receiver once. On 13 throws a steering command changed when opponent tracks were removed from the same view, with seven intended catches, two other catches and four loose balls. This measures a forced correction in the sampled flight interval, not thirteen losses. Categories may overlap. The steering control removes opponents for the observer check only.

**The 60 are not 60 refusals.** The logger samples the closest recorded hand workspace. Of these 60, 32 had already chosen Catch and switched (23 Run, 7 Block, 2 Stay), three chose it later, two were swatting, 21 had a competitive raw catch but lost on the decision comparison or persistence, and two had a lower-valued catch. Of the 21, 16 ran and five stayed. Across the 403, 24 had no new Catch choice after release, including a pre-existing catch. On 35 of the 60, nobody touched the ball. A named word does not remove judgement error or force a catch.

With no warning delivered by release, 158 throws averaged 83.0% believed, 26.6% caught and 29.1% intended first-hand contact. With delivery, 245 averaged 85.3%, 64.1% and 65.3%. The grip model cannot explain this gap. The new multi-outlet prior separates response from presenting hands conditional on a reachable path. For each warning state it counts opportunities excluding opponent first touch, attempts at closest approach or hand contact, reachable attempts including observed hand contacts, then first intended hand contacts. No completion labels enter. The passer mixes joint chances using predicted audibility and delivery time. He cannot read receipts. Public personnel determine whether there is another outlet even during a track gap. The physical catch model remains unchanged.

| Training on separate 6400000–6790000 blocks | Opportunities | Attempts | Reachable attempts | Hands |
|---|---:|---:|---:|---:|
| Lead choices, no delivery |304|220|211|86|
| Lead choices, delivery |491|449|426|307|
| Revised choices, no delivery |290|206|194|81|
| Revised choices, delivery |482|450|429|316|

Second measurement at c2216d83 after the first selection change. The first estimator divided hands by retrospective reachable attempts and treated that as conditional on predicted opportunity. The two denominators differed. [Second trial](second/bands.csv) at c04a7164 missed overall by 10.024 points, with gaps of −15.09 and −11.12 points in the 40–50 and 50–60% bands. It passed the isolated short-pass test. Its 5 m free outcome and all other single-outlet tests were rerun on exactly those starts since the last change only applies with another outlet. The final open and PL2 starts are disjoint from both earlier runs.

**Final estimate.** Use the same 777 training launches and the same 397 first intended hand contacts. Keep the two response rates from the revised choices. Estimate conditional hand presentation against the opportunities the passer estimates, instead of mixing an oracle run with a probabilistic one. For each row let h be his warning probability by release. Recover it from the logged response mixture and the [known generating policy](training-policy.txt). Set x = (1 − h, h). Remove the old joint response/presentation prior and conditional grip from the forecast to obtain g, the available opportunity including lane survival and physical geometry. Both x components and g must be in [0,1]. Fit joint rates j from the two first-touch moments

    sum(g x xᵀ) j = sum(x observed_first_hand)

The three distinct matrix entries are 186.914, 68.631 and 337.526. Weighted first-hand counts are 121.021 and 275.979. Joint estimates are 0.37526 and 0.74135. Dividing by response produces the conditional palm values 0.52828 and 0.79407. The [runtime file](../../../../engine/rules/presentation-v2.txt) holds opportunities, attempts and that conditional estimate. No completion or validation labels enter this fit. The observer script inverts the generating estimate, never an observed outcome. No term depends explicitly on distance or arc.

The H9 shared hand and velocity laws, the single-outlet response model and every physical standard are unchanged.

## Choice and trade-offs

[Isolation](https://github.com/drelenj/beastball_simulator/actions/runs/51613343649) on the same 480 starts, before the second estimate or short-pass changes. Forecast only moved the share travelling at least 20 m from 320/403 (79.4%) to 290/380 (76.3%). There were 23 fewer throws and 14 more goals. Target success rose from 49.4% to 51.3% per throw but absolute intended catches fell from 199 to 195. Receiver only left 320/403 long. Both together gave 202/380 intended. [Open outcomes](open.csv) separates each stage.

[Alternatives](alternatives.csv) lists every throw for lead, forecast alone and the fresh pair. The highest raw EP pass with a strictly shorter aim at that decision is shown across all partners. Blanks mean none shorter in that menu. Plan distance is from the decision body, distance from the actual release. On lead 294/403 had a shorter option, 12 with higher raw EP before judgement and persistence. Forecast only gave 242/380 and 12. No distance or arc term was added.

## The 5 m free runner

[One-at-a-time reversals](free.csv) on H9 af099169, 4100000–4250000, all 96 free 5 m slots preserved. The H9 ball-only build had 88, H9 had 72. The largest single change was 8ca8669a. With just the height credit withdrawn, 94 secured, 23 gained and one lost. All 96 were direct in both builds. Mean release went from 1,014 to 652 ms, speed from 17.07 to 12.91 m/s and planned flight from 798 to 1,037 ms. Foot correction had been priced through arrival even when the receiver motor coasts through its final stroke. The repair preserves earlier recovery and reserves the motor's existing early_s interval. This is a conservative estimate, since the actual switch also depends on whether the palms have a coasting solution.

For b6a62e86 the combined undo includes the dependent guard. Pace, inbound direction and late lock are separate subchecks. The 2108a38c row restores its immediate predecessor's pooled values, old_H8_response also removes the earlier 71c98307 fit which was overwritten. The height undo restored the pre-8ca8669a integral while retaining later edits. a7af3c26 cannot affect a trial with an active outlet and bfe36647 has no rival here. Observer-only and archive commits have no player policy. Diagnostic controls trial-out, tilted-out and coasting-out respectively compare the two secondary edits, adding projected track uncertainty, and reserving the coasting interval instead. The projected uncertainty trial scored 73 and was discarded.

[First fresh trial](first/pairs.csv) at 5f4fc8e7 gained only one free reception. It lost 14 standing and 28 called receptions at 5 m. Other PL1 lost 3.125 points and the [50–60% band](first/bands.csv) missed by 11.08 points. Both secondary changes were withdrawn at a92d1e40. [Final gates](CHECKPOINT.md) use another independent bank.

### What moved outside the free 5 m cell

[One change at a time](isolate.csv) on the 1,152 H9 starts. Control is the repaired receiver and forecast with the old height rule. Coast adds only the change to steering time. The last two columns each add one secondary change to Coast.

| PL1 catches / 96 | Control | Coast | Coast + lateral | Coast + pace |
|---|---:|---:|---:|---:|
| Standing 5 m |94|94|90|94|
| Free 5 m |72|83|78|83|
| Called 5 m |89|89|74|81|

The lateral alteration changed 58 standing launches and all 96 called launches relative to Coast. It changed the throw before the catch. The pacing alteration left all 96 called launches identical but gained three and lost eleven catches, changing the receiver's schedule. The final build keeps neither secondary change. [Isolation run](https://github.com/drelenj/beastball_simulator/actions/runs/51616291995).

On the separate final PL1 starts the free 5, 10 and 15 m cells changed by more than five points. [Release measurements](mechanism.csv) show every gained reception in these three cells followed a changed launch. These two-player scenes have no other outlet and no reason to defer to a teammate. The second-outlet prior does not apply. The height recovery correction changes the passer's choice. At 5 and 10 m mean release moved earlier by 178 and 289 ms respectively. At 15 m it stayed at 636 ms, but mean designed flight changed from 1.50 to 1.71 s. First hand contacts were unchanged there at 91/96, while secured passes rose from 83 to 89. The hands did not acquire a new physical ability.

### Reproduction

Use the Release cx_decide and cx_minute targets on Linux. The four workloads are archived in the [review](https://github.com/drelenj/beastball_simulator/actions/runs/51610630852), [choice isolation](https://github.com/drelenj/beastball_simulator/actions/runs/51613343649), [second training](https://github.com/drelenj/beastball_simulator/actions/runs/51614430941) and [final paired](https://github.com/drelenj/beastball_simulator/actions/runs/51617892043) workflows. See each revision's cxh10.yml and h10_bank.sh for the build combinations and seeds. Merge each run's samples-* artifacts into a separate directory, preserving the build folders. From the repository root run the following commands using those four directory names.

```sh
for bank in review study training finalbank
do
  python engine/tests/human/h10.py "$bank"
done
python engine/tests/human/h10_report.py review study finalbank audit/native/cx/h10
```

For the additional [final forecast-only comparison](https://github.com/drelenj/beastball_simulator/actions/runs/51618732718), the price10 workflow restores the three lead receiver sources and associated probes before compiling. Use h10.extract on the price_only folder with group old and the same column selection as alternatives.csv. An initial local attempt mixed two incompatible Search layouts in separate compilation units. It crashed at startup. I discarded it and used a clean build for the reported isolation.

The generated training/update/presentation-v2.txt must match engine/rules/presentation-v2.txt. The probe files are observer outputs and are never loaded as athlete inputs. Enumerated families use engine/include/cx/decision.hpp. Catch action is 1, swat 2. Spare time is from the path audit. Left counts backup decisions with a live word to another player and no catch offer, including pre-sighting decisions. Returns indicates a later backup catch selection. For the narrower B diagnostic above, require a ball track as well. No suppression cause is inferred from an empty menu alone.
