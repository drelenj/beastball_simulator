# OWNER BRIEFING

1. I tested hand placement before changing how athletes read the ball. With perfect information and full technique, the original motor got both palms inside the window on 1,154 of 1,178 reachable P1 paths and four of four reachable live paths.
2. Athletes can now combine sightings, correct a movement between decisions, plant for a reaching step, carry one follow-up and resume one interrupted plan. In the final P1 grid 89 of 4,704 passes were secured. In D10 none of six was secured.
3. There was one reachable D10 pass on the actual paths. The motor checks cover specific scenes for every skill. The best possible path in a changing crowd remains unproven.
4. The local cost limits passed with profile-guided and link-time optimization. Release alone missed the nearby attack and Keeper limits. The live catch sample is too small to establish reliability.
5. I recommend that Claude review the motion proofs, the new forecast assumptions and the failed or sparse cases before DreLen decides acceptance.

# CX-6G checkpoint

Base `0896b4bf` on `codex/cx-6f`. Work branch `codex/cx-6g`. Python simulation, rosters and Python references are unchanged.

**DESIGN COMPLETE** applies to the lead's [PRISM 0 contract](cx/IDEAL_SPEC_part3d_PRISM0.md), [flight observation](cx/IDEAL_SPEC_part3a.md) and [chains](cx/IDEAL_SPEC_part3c.md) from `6e7f6a8ce`. **IMPLEMENTED** describes the C++ changes below. **TESTED** applies to the listed samples and controls. The [18-skill register](cx/decisions/cx6g/AUDIT.md) lists all nine items before and after, including partial implementations. [Experiment notes](cx/decisions/cx6g/README.md) give formulas, keys, limitations and rerun commands.

## Gates

| Check | Evidence and result |
|---|---|
| Python | 1,830 tests and 23 subtests passed. No source, workbook or reference edits in the Python engine. |
| Local C++ | 8/8 local CTest cases in Release across two invocations. Supplementary optima also tested in the standalone motor command. Standards scan passed with 297 sourced parameters. |
| Earlier signatures | [Per-table hashes and explanations](cx/decisions/cx6g/signature_changes.csv). The contact law, ball stepping and profile data are unchanged. |
| M1 | Pass for the 95% palm criterion before and after. [Additional form controls](cx/decisions/cx6g/forms.csv) and [motor checks](cx/decisions/cx6g/motor.csv) cover the isolated objectives in the audit. No global optimality claim. |
| M2, M6 | [21 precision groups](cx/decisions/cx6g/precision.csv) of 32,768 each. All pass bias, deviation and monotonicity checks. Tackle and block head or neck overlaps go from 3.44% and 3.51% at rating 0.4 to zero at 1. These are aimed strikes, separate from live verdicts. |
| M3, M4 | Course corrections landed before and at the deadline. The correction 1 ms late did not. Hand preparation started at 25 ms and plant at 50 ms without a second choice. Re-load timing checked from three poses. |
| M5 | Both mirrors selected run, lunge, jump and dive in increasing reach cases. A full lunge at 2 m/s entry covered 1.565 m with exit speed 1 m/s. |
| M7 | Shot released 273 ms after secure with the transition clock running from contact. First carry stride 1 ms after secure. Interrupted carry resumed on valid recovery and was discarded on invalid recovery. |
| D2 | Hidden-truth twin checks passed. The comparison includes the separate whole-spell forecast. [Choice log](cx/decisions/values.csv) and [paired search](cx/decisions/comparison.csv). |
| D3 | catch PASS, intercept PASS, drop PASS, boundary PASS, goal PASS, tackle PASS, strip PASS. See the [marginals](cx/decisions/marginal.csv) and [probability bins](cx/decisions/bins.csv). |
| D10, longer possessions | All 42 plays ended, including four Drive Clock endings. All 16 longer fixtures ended. |
| Cost | Nearby attackers, nearby defenders, Keepers and Archers passed in the optimized build. Far groups reported. Carrier cost deferred by the lead. Full 42-play compiler-profiled replay on one logical CPU with no concurrent build. Release and concurrent costs retained. |
| Linux, Windows and sanitizers | The CX foundation workflow runs on push. See the run for this checkpoint for host and sanitizer verdicts. |

## Catch controls and flight error

I ran the controls in order. Commit `4ce74a91` replayed the original paths before any sensor change. Commit `a3c75f5b` isolated the ballistic filter. The final build includes precision, movement selection, timing, follow-up choices and new opponent-response estimates. Different builds can produce different running paths and first contacts. Comparisons within each row keep those paths fixed.

| Stage | Perfect beliefs, full technique | Perfect beliefs, actual technique | Actual beliefs, full technique | Actual beliefs and technique | Receiver error | Keeper error |
|---|---:|---:|---:|---:|---:|---:|
| [CX-6F controls](cx/decisions/cx6g/base/M1.csv) | 1154/1178 | 1142/1178 | 42/1178 | 34/1178 | 0.624 m | 0.475 m |
| [Fusion alone](cx/decisions/cx6g/fusion/M1.csv) | 1219/1235 | 1208/1235 | 288/1235 | 253/1235 | 0.268 m | 0.199 m |
| [CX-6G](cx/decisions/cx6g/decisions/M1.csv) | 1409/1431 | 1377/1431 | 385/1431 | 330/1431 | 0.242 m | 0.203 m |

The last two columns are median errors of delivered forecasts with less than 100 ms left to the meeting. The full distributions by lead time are in [baseline](cx/decisions/cx6g/base/path_errors.csv), [fusion](cx/decisions/cx6g/fusion/path_errors.csv) and [final](cx/decisions/cx6g/decisions/path_errors.csv). The filter propagates position and velocity together, retains their covariance on each axis and restarts on evidence of a changed flight. The Kalman approximation omits covariance between axes. An unobserved touch cannot reset an athlete's track by itself.

For each stage, the adjacent `P1_arms.csv.gz` and `live_arms.csv` contain per-pass records. The experiment fixes the path, meeting instant and shoulder frame. It asks whether the two hands could reach, regardless of whether the athlete elected to catch. The first segment column records the actual play. Arm a uses perfect information and maximum technique, b only perfect information, c only maximum technique and d neither. At maximum technique the spec retains 13.7 mm of scatter per palm axis. Vector magnitudes of the three sources of error do not add to the final gap.

|sample|arm|n|reachable|inside|share|observed|median_belief_m|median_placement_m|median_slew_m|median_gap_m|
|---|---|---|---|---|---|---|---|---|---|---|
|P1|a|4704|1431|1409|0.9846|1431|0.0000|0.0321|0.0000|0.0321|
|P1|b|4704|1431|1377|0.9623|1431|0.0000|0.0885|0.0000|0.0885|
|P1|c|4704|1431|385|0.2690|1131|0.2711|0.0934|0.0000|0.2869|
|P1|d|4704|1431|330|0.2306|1131|0.2711|0.1375|0.0000|0.2976|
|live|a|6|1|1|1.0000|1|0.0000|0.0252|0.0000|0.0252|
|live|b|6|1|1|1.0000|1|0.0000|0.0705|0.0000|0.0705|
|live|c|6|1|0|0.0000|1|1.9842|1.2270|0.0000|1.2502|
|live|d|6|1|0|0.0000|1|1.9842|1.2274|0.0000|1.2504|

## Live and isolated results

D10 counts a save on Keeper contact without a goal. Shot families and saves are reported as observed. Carries are distinct forecast spells. [Play records](cx/decisions/cx6g/D10.csv) include every seed. [Head incidents](cx/decisions/cx6g/heads_by_state.csv) use the struck athlete's state. A lunge or dive is counted at motor launch. [Lunges](cx/decisions/cx6g/lunges.csv) list the steps.

|sample|n|passes|complete|carries|tackles|shots|goals|hand|body|save_rate|direct|high|bounce|dives_per_play|lunges_per_play|heads|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|CX-6F|42|5|0|4|1|37|23|0|9|0.2432|24|0|13|6.2381|0.0000|187|
|filter|42|5|0|4|0|37|18|3|11|0.3784|23|0|14|9.8810|0.0000|341|
|CX-6G|42|6|0|8|1|35|12|2|12|0.4000|28|6|1|8.4524|0.4524|489|

|sample|state|teammates|opponents|flagrant|
|---|---|---|---|---|
|CX-6F|standing|45|56|43|
|CX-6F|airborne|0|0|0|
|CX-6F|diving|21|15|7|
|CX-6F|prone|27|15|14|
|CX-6F|falling|5|3|1|
|filter|standing|104|63|52|
|filter|airborne|0|0|0|
|filter|diving|52|33|13|
|filter|prone|49|16|13|
|filter|falling|14|10|3|
|CX-6G|standing|112|97|72|
|CX-6G|airborne|0|0|0|
|CX-6G|diving|72|18|4|
|CX-6G|prone|90|40|35|
|CX-6G|falling|35|25|1|

The [longer possessions](cx/decisions/cx6g/drives.csv) impose ground carries and contact. Forty scrimmages produced 32 tackles, eight strips, eight changes, two arrow releases and no freezes. No passes, shots, dives, lunges or head incidents occurred in these controls. No save denominator exists there.

[P1](cx/decisions/cx6g/P1_stages.csv) also has breakdowns by [distance](cx/decisions/cx6g/P1_m.csv), [rating](cx/decisions/cx6g/P1_catching.csv), [facing](cx/decisions/cx6g/P1_away.csv) and [route and warning](cx/decisions/cx6g/P1_route_warn.csv). The K1 [map](cx/decisions/cx6g/K1_save_map.csv) and [rating rows](cx/decisions/cx6g/K1_by_rating.csv) use 910 bracketed flights. Hand and body columns in K1 count touches, including contacts followed by goals.

|sample|n|heard|seen|meet|set|first_hand|first_body|complete|
|---|---|---|---|---|---|---|---|---|
|CX-6F|4704|1030|4182|3195|1464|6|962|5|
|filter|4704|1030|4182|3210|1617|40|1010|36|
|CX-6G|4704|1030|4177|3485|2274|105|1236|89|

|sample|family|n|hand|body|touches|saves|save_rate|
|---|---|---|---|---|---|---|---|
|CX-6F|hard|350|8|124|132|103|0.2943|
|CX-6F|lob|147|2|23|25|18|0.1224|
|CX-6F|bounce|413|3|128|131|82|0.1985|
|filter|hard|350|52|130|182|153|0.4371|
|filter|lob|147|39|16|55|52|0.3537|
|filter|bounce|413|26|194|220|161|0.3898|
|CX-6G|hard|350|53|138|191|171|0.4886|
|CX-6G|lob|147|40|28|68|62|0.4218|
|CX-6G|bounce|413|24|198|222|183|0.4431|

## Forecast checks

|outcome|n|forecast|observed|se|result|
|---|---|---|---|---|---|
|catch|6|0.1014|0|0.1229|PASS|
|intercept|6|0.0001|0|0.0041|PASS|
|drop|6|0.8985|1|0.1230|PASS|
|boundary|6|0.0000|0|0.0000|PASS|
|goal|35|0.4626|0.3429|0.0837|PASS|
|tackle|8|0.1161|0.1250|0.1110|PASS|
|strip|8|0.0000|0|0.0000|PASS|

The [ledger](cx/decisions/predictions.csv) uses the same event labels and threshold as CX-6F. On every shot seed in the [pre-prior probe](cx/decisions/cx6g/unseen_before.csv), no Keeper was in the shooter's delivered tracks at his first shot choice. Save probabilities were all zero. A publicly eligible but unobserved Keeper now contributes an uncertain goal-mouth prior only to shot pricing. A real track replaces it. No opponent truth is consulted.

Carry forecasts were compared with events lasting beyond the first manoeuvre. On seed 41 the credited fall came 2.113 s and 13 choices from the initial decision. The [action forecasts](cx/decisions/cx6g/before_approach.csv), [intercept-path control](cx/decisions/cx6g/path_probe.csv) and [certain pursuit control](cx/decisions/cx6g/conditional_pursuit.csv) remain separate. The new estimate resolves continuation into a possible release or first challenge using the athlete's menu and his estimated pursuit probability. It is frozen before the first action, and does not substitute a later forecast, add EP or alter selection. This is a new engineering assumption for review. In particular the first-action result still misses the whole-spell tackle test. Eight spells cannot establish league calibration.

## Cost and verification

|group|decisions|median_us|p90_us|
|---|---|---|---|
|carrier|207|6693.7310|12399.9830|
|near|9712|57.9910|86.1580|
|far|6896|53.7540|83.9040|
|keeper|2837|54.8910|81.6610|
|archer|2775|23.6450|32.5880|
|carrier_search|120|11015.3145|12824.4170|
|defender_near|10918|45.6175|137.5830|
|defender_far|5924|40.9755|83.0930|

Run `CPU=2 engine/tests/decision/bench_prism0.sh build-pgo` from the repository root with GCC on Linux. The local CPU was an AMD EPYC 9V74. The [Release](cx/decisions/cx6g/cost_release.csv) replay took 74.31 µs for nearby attackers and 69.64 µs for Keepers. [Profile guidance alone](cx/decisions/cx6g/cost_pgo.csv) took 61.80 and 56.75 µs. The table above also uses link-time optimization, direct external calls and the native vector build. The timed run includes all 42 plays, including the two compiler training scenes, 3 and 27. The play ledger and predictions matched Release byte for byte. The hard medians are 60 µs for near and Keeper, 50 µs for Archer. The smaller aims and the far groups remain reported.

The fast search and stepped reference selected the same action in 73,435 of 73,453 paired choices with no missing choices. Median and p99 regret were zero, and the maximum was 1.46 × 10⁻¹⁶ EP rounded up. All 146 paired carrier choices agreed. The independent hidden-truth comparison covered 143,402 menus and 5,789,963 actions.

The price of identical movements is shared across catch and swat forms. The facing, effort and relative speed at each sampled meeting are computed once. No target, action or rating draw was removed for timing.

## Cross-platform correction

The first CI proof found different menu values even though the plays agreed. Windows and forced scalar Linux produced 0.13863130251238751 for the first direct 2.99 m catch in the replay grid. The vector path produced 0.13863149241716707. At zero flight time the scalar shortcut had treated the intersection as certain. Launch uncertainty vanishes there, but the independent palm error remains. Both paths now integrate the same disk nodes. The original packed result and checksums are retained. Run the ordinary command with `CX_SCALAR=1` for the portable path.

The fitted decision responses must be last in the physical standards file because the seed tool regenerates that suffix. Moving the four new parameter lines above the marker restores the seed check with identical parameter values.

## Proposals for review

- Review the absent-Keeper assumption and the single-challenge approximation independently of the motor changes. Compare predicted pursuit against actual pursuit over a larger sample before carrying the forecast to longer possessions.
- Use the per-pass records to separate route arrival, time without a usable sighting and final palm error. Only one of the six live deliveries was reachable on its recorded path.
- Extend the oracle from the isolated objectives to competing paths through moving traffic. Report bounds on any gap to the optimum.
