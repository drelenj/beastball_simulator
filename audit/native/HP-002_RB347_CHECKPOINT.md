# RB-3.47 checkpoint

## OWNER BRIEFING

1. Native records possession moments for the field-position table. The carrier can use expected points to compare carrying, shooting, passing and handing off. The support-lane fix has its own switch.
2. The scenario carrier runs into open space ahead of a sideways pass and values an exchange to an equally pressured teammate below holding the ball. The observer and the two new behaviour switches are opt-in.
3. Broader playing effects of the two optional configurations remain unmeasured. The training soak measured FINAL3_K10.
4. All delivery gates passed.
5. Use the pinned configurations for the lead’s lab and soak review.

| Work | Status | Evidence |
| --- | --- | --- |
| VALUE-1A observational records | DESIGN COMPLETE / IMPLEMENTED / TESTED | Observer scenario. Full-match identity reproduced. |
| VALUE-1A fitting | DESIGN COMPLETE / IMPLEMENTED / TESTED | Full fit from all 210 games. The reference workflow independently reproduced the table bytes. |
| VALUE-1B carrier menu | DESIGN COMPLETE / IMPLEMENTED / TESTED | Two controlled scenarios at 1.00 and 0.70, full-match references and exact lane checks. |
| Support lane | DESIGN COMPLETE / IMPLEMENTED / TESTED | Exact replay with the switch enabled. Applied the two source-file changes from `84b086312788c38fd272496cbc7c57c454999102`. |
| League fit and config references | DESIGN COMPLETE / IMPLEMENTED / TESTED | 210 complete games, two byte-identical fits and two local references reproduced on Actions. |

Parent `78e57427ed80037f6058e281e3b16f08a5ac3833`. Local and workflow runtime CPython 3.13.5. Source branch `codex/rb-3-47`. Training run [48426733728](https://github.com/drelenj/beastball_simulator/actions/runs/48426733728). The first submission used Ubuntu 26.04 and could not install CPython 3.13.5. The training and replay jobs use Ubuntu 24.04. Replay run [48428227087](https://github.com/drelenj/beastball_simulator/actions/runs/48428227087).

## Observation and fitting

The observer reads the rules engine at emitted control, pass, shot, completed or fumbled handoff, and tackle events. It records live time, passive possession, planar distance to the attacked goal centre, lateral distance from midfield, tackle count immediately before tackle adjudication, time on the play clock, and distance to the nearest active opponent. Opening control uses the controlling team before the first passive possession is established. Each outcome is the sample team's score increase at the next passive-possession change. A period reset or match end closes the remaining samples at the score then. Handoff resolution and the receiver's control are separate events. The observer writes samples to the soak record.

The fitter uses 10 m distance bins, lateral splits at 15 and 30 m, tackle count, clock split at 10 s and pressure split at 3 m. It stores the count, mean and sample standard error for each observed cell. The reported SE describes individual moment samples, which can share possessions and games. Runtime lookup requires 30 samples and drops pressure, then clock, then lateral. A sparse distance/tackle cell is used before the pooled mean. The runtime continuation after the third tackle or after clock expiry is zero.

```sh
python3.13 -m audit.native.soak.run --value-moments play FINAL3_K10 /tmp/value-soak 0 1
python3.13 -m audit.native.value.fit --full-schedule /tmp/value-soak/games audit/native/value/value_table.json
```

## Menu values

- **Carry.** Let `H` be aim distance capped at the existing 15 m planning horizon and `F` the existing free-run distance before a defender can reach the path. Take the spot `F` metres along the aim and compute travel time with the carrier's acceleration and braking. The estimated probability of reaching the planned continuation is `clamp(F/H, 0, 1)`. This interpolates between a clear and blocked planning horizon. Evaluate the successful continuation and the pressured next-tackle continuation there, deducting travel time from the clock. Holding uses the current location value.
- **Shoot.** Use the existing shot plan and scoring table. Expected points are the award for a hit multiplied by `(0.28 + 0.11 × clamp(margin, 0, 4)) × exp(−distance/45)`.
- **Pass.** Use the existing low-arc, drag-adjusted arrival-clearance calculation and take the spot of minimum clearance as the predicted interception location. Estimate `P(intercepted) = clamp((lane_margin_buffer − clearance)/(2 × lane_margin_buffer), 0, 1)`. Estimate `P(complete | not intercepted)` with the existing catch-energy curve at design miss 0.4, nominal release speed, and the public team Catching input. The rest is loose. Project receiver and defenders through wind-up, flight and the 0.35 s gather. The opponent continuation uses tackle zero, a fresh clock, and pressure from the carrier and projected teammates. An unsecured loose ball has zero credited continuation.
- **Handoff.** Estimate exchange time from the existing Ball Handling clock. Apply the same catch-energy curve to relative hand speed and projected separation beyond combined arm reach, with one ball radius of tolerance. The gather factor is the projected nearest opponent distance divided by 3 m, capped at one. Its failure branch credits zero loose continuation and it has no flight interception term. The same no-immediate-hand-back window remains active.
- **Special options.** Lane and QUICK retain their existing continuation-points conversions when mouth routes are available. Outside that branch they retain the play-specific utility values, which have no existing points conversion. Existing mouth-route and stretch values already use scoring points. Contact carries and the Archer cut use the carry anchor plus their established adjustments. The JET exchange keeps its scripted priority and its handoff or toss timing. Archer-threat pass/handoff alternatives keep their existing freeze-response valuation because they have their own threat-conditioned calibration. The hand-back filter also covers the latter. Routine passes omit the pressure bonus and ordinary handoffs compete by value whenever legal and in reach.

The same league table is loaded before kickoff and stamped into the config digest. Values use personal belief tracks, own-body information, public rules and the existing teammate Catching input. The selector still applies the existing rating error with width `0.75 × (1 − rating)`.

## Gates

| Gate | Result |
| --- | --- |
| a. Full suite `pytest b1 native` | 1,016 passed, 23 subtests passed in 689.34 s. See `value/gates/pytest.txt`. |
| b. Legacy rows unchanged | Six legacy rows and the pinned FINAL3_K10 full-match identity reproduced. |
| c. Observer identity with flag on | Passed with 1,663 samples. Exact hashes in `value/gates/observer.txt`. |
| d. Deterministic fitter | Passed. The replay workflow recomputed the full table and compared it byte for byte against the collector fit. |
| e. Controlled carrier choices | Both passed at 1.00 using the fitted table. At 0.70 both chose carry. See `value/gates/fitted-scenarios.txt`. |
| f. Determinism, one lane vs four, two games | Passed. Garvian–Ala seeds 1 and 2 matched exactly on one and four lanes with FINAL3_K10_V1SL. See `value/gates/lanes.txt`. |

No canon questions arose. Catch and reach probabilities are planning estimates. The full-match effect of using the table remains to be measured.


## Training table

All 210 games finished with invariants passed and no missing records. The 342,882 moments populated 612 cells across the four lookup levels. Singletons have no sample SE.

| Fields retained | Cells | Samples per cell | SE range (points) |
| --- | ---: | ---: | ---: |
| Distance, tackles, lateral, clock, pressure | 324 | 1–28,666 | 0.000000–1.000000 |
| Distance, tackles, lateral, clock | 167 | 1–36,197 | 0.000000–0.635959 |
| Distance, tackles, lateral | 86 | 1–36,213 | 0.000000–0.143709 |
| Distance, tackles | 35 | 1–44,344 | 0.000000–0.065239 |

SHA-256 `88725071f1345dd74a6eb7c6e2ed9d1a744e47eec39291e247bcb26caa8b89c4`.

The raw schedule, compressed games and fit output are under `audit/native/value/soak/` on evidence commit [b2120fb9ba64d355ce6e773a2c017a39b48ec574](https://github.com/drelenj/beastball_simulator/tree/b2120fb9ba64d355ce6e773a2c017a39b48ec574/audit/native/value/soak).


## Garvian Guardians vs Ala Apex, seed 1

| Configuration | Score | Trace SHA-256 | State SHA-256 | Config digest |
| --- | --- | --- | --- | --- |
| `FINAL3_K10_V1` | 56–36 | `bc97ea544a29029ca2a10b9897d2f392ba5db3b2c21e362701f0fcf474f78905` | `a949c0e7e548d738f0d64457606dbb9397f142247ec2cbb60069425d3a041f9c` | `2dbbc6690dfcc7fb2d0a08a36cd832f58d921a7a8fcd971dc386b3202fc3c7b7` |
| `FINAL3_K10_V1SL` | 46–45 | `a301b39c55b1c4e25d9a0b3cf9a251f3ea6a9f3cd1f1c88eb7441bd1847085aa` | `1e617f1fbc2a4a8d33a971a97dc20ddc9d3fa2fa75abab0268c9ce6ee567b0b2` | `a98de753f37db14949b2b98c63e3c1f27d5872959d9f7d25042d5d6fe4f8b468` |

Both signatures matched between the local CPython 3.13.5 runs and the independent Actions runs. The one-lane and four-lane runs also matched each other for Garvian–Ala seeds 1 and 2 at FINAL3_K10_V1SL. The raw records and box scores are on replay commit [18fa12a71292c5bf77117a9d6a49e797c189b6ee](https://github.com/drelenj/beastball_simulator/tree/18fa12a71292c5bf77117a9d6a49e797c189b6ee/audit/native/value/verification).
