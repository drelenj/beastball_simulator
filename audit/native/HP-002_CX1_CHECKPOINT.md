# OWNER BRIEFING

1. **Accomplished.** CX-1 froze the Python reference, measured which code actually ran, audited the nine registers and the 54 decision findings, and established the first C++20 library.
2. **What works now.** The command line and Python tools can check captured states, reproduce Python random streams, compare geometry and run independent flight and freeze tests. Linux and Windows built the library, command line and bindings.
3. **Unimplemented or unproven.** CX cannot play or resume a match. The C interface is a set of stubs. Skill learning, movement, coaching, contact, full officiating and calibration remain future work. The measured C++ timings apply only to the proof functions.
4. **Blocking.** No build blocker. The next gameplay contracts need the lead’s ideal specification. Section 14 of the supplied rulebook now records answers to six questions in the brief. The Keeper data outlier, long-shot target and coach scope remain open.
5. **Recommended action.** Have the lead review the proposed transfer boundaries below and reconcile the source dates with DreLen before using the classifications to commission CX-2.

## CX-1 checkpoint · 16 December 2026

**IMPLEMENTED** for the C1 foundation and named proof cases. **TESTED** on the inputs and platforms below. The classification is a proposal for independent review. No Python match source, reference data, Python suite or soak workflow changed.

## Evidence

|Gate|Result|Evidence and limits|
|---|---|---|
|a · Python|PASS|[1,830 tests and 23 subtests](cx/data/suite.txt) passed under CPython 3.13 in 1,413.62 s. The suite and existing reference definitions are unchanged. Only the requested builds were replayed.|
|b · reference|PASS|Annotated tag [ref/rb-3-52](https://github.com/drelenj/beastball_simulator/tree/ref/rb-3-52) on origin, tag object `c63a6e81df4086efe17be2e01f6c770232a1e354`. All three seed-1 scores and digests matched preflight.|
|c · census and audit|Delivered|[Active path](cx/ACTIVE_PATH.md), [classification](cx/CLASSIFY.md), [rule crosswalk](cx/RULES_MAP.md), [profiles](cx/PROFILE.md) and register evidence below. BM-06 has an observable proxy only. No causal turning count can be inferred from an observed trajectory.|
|d · CPython RNG|PASS|[Seven million comparisons](cx/data/rng.txt), 1,000,000 per method, including string seeding and state exchange. Bit comparisons ran on Linux.|
|e · snapshots|PASS|100/100 byte-identical round trips and Python state digests. Independently checked both hashes through the standalone Linux CLI on all 100 inputs.|
|f · verification|PASS|[PARITY and SPEC results](cx/data/proof.txt). 4,400 zone and 100 aperture comparisons. Two independent scenario verdicts with Python alongside.|
|g · CI|PASS|[CX foundation run 49928472454](https://github.com/drelenj/beastball_simulator/actions/runs/49928472454) on `cd374be`. [Push checks](../../.github/workflows/cx.yml) repeat on every codex/cx-* push.|
|h · platforms|PASS|Linux standalone CTest and CLI plus pybind11 harness. Windows MSVC build including bindings, CTest and rule-source verification. Linux runs the Python cross-engine checks. No C# client test.|

### C0 reference and profiles

Frozen Python commit `0eeb037a0207de4a69d38304564e91da8fd63805`. The K10 workbook uses explicit ratings. The [hosted measurements](https://github.com/drelenj/beastball_simulator/actions/runs/49924716472) ran the same soak build used locally. The [profile report](cx/PROFILE.md) includes the five game rows, the three top-40 cumulative tables, subsystem time and the inclusive driver breakdown. Profiled and capture games agree on all four C0 paths. Every replay ended final with invariants passed.

|Build|Seed|A|B|Steps|Trace|State|Config|
|---|---|---|---|---|---|---|---|
|FINAL5_K10|1|68|141|31121|52ff11dcb30ae42eef859397cb3e7958b19eb9d909eaa9e5728296154d6b98b2|4d47381c1ed98553460f87b62c6a62853053a96217729af9ede900e76866a473|19c069e3024005f14adcc85e66f46834c011128c5022440e11131ee3fcf753ea|
|FINAL4_K10_ATLAS_EB7|1|124|154|34329|b38e656c814843e69941dfe0c5a14e1a584b39454f261007623fe93e8699f113|763f829988a81aa07ff418f6dcc9184216fcc7fd2816d392cf29564e43da32a7|4c7f8881138e762481cb99fb025cc5495e6dd98548f28f0519b05184971e7cb4|
|FINAL4_K10_PC7|1|83|106|31516|3e25b44f94b39a7923040605134e3069730b74e58ccf4daab86d89ed835c33ef|1a4a0b2a37a2933f8d3e5402f89b8337ec8dacbe924c422d0bfb7aac358a1486|830167c4e3ad434526178f456688ad865c6e5df58064419ec3fcca41341f598e|

|Environment|Python|Steps|Decisions|Plain s|Steps/s|Decisions/s|Profile s|Calls|
|---|---|---|---|---|---|---|---|---|
|Local PC7|3.13.5|500|4227|4.4161|113.22|957.18|9.746|18192793|
|Hosted PC7|3.13.18|500|4227|6.7374|74.21|627.39|13.613|18374824|
|Hosted FINAL5 full|3.13.18|31121|254227|245.7829|126.62|1034.36|—|—|

|Profile|Sensing %|Cognition %|Physics %|Observation %|Orchestration %|
|---|---|---|---|---|---|
|Local PC7|31.31|28.41|23.4|12.06|4.83|
|Hosted PC7|32.16|29.19|22.54|11.79|4.32|
|Hosted FINAL5|30.71|29.14|24.33|11.55|4.27|

The local and hosted 500-step PC7 runs produced 4,227 decisions. Timed and profiled drivers at each site agreed on their terminal state hashes. The two short profiles counted about 18.2 and 18.4 million calls respectively, including builtins, compared with the earlier 17.8 million. The full FINAL5 seed-1 cProfile run counted 1,103,507,759 calls and took 789.79 s including setup and output. Use the plain 245.7829 s timing for match advance throughput. These are single observations on different machines.

### Active path

|Subsystem|Distinct code keys|
|---|---:|
|Cognition|369|
|Orchestration and records|264|
|Rules and referee|188|
|Coaching and ATLAS|136|
|Locomotion and body|78|
|Contact and blocking|72|
|Restarts|57|
|Fatigue and rotation|40|
|Perception and memory|40|
|Observation construction|29|
|Ball flight and material|22|
|Catch and transfer|22|
|Substrate and installers|11|
|Generated|9|

The four game profiles yielded 1,337 distinct filename, name and first-line keys. Of these 1,137 ran in both builds, 8 only in FINAL5 and 192 only in EB7. The [census](cx/ACTIVE_PATH.md) splits cognition by path and reports both configuration membership and local guards. Code objects come from cProfile's interpreter hook, counted before any filename-based source lookup. We used the captured patched bodies and final wrappers. Library and builtin rows remain in [raw profiles](cx/data). A reached function may contain untaken branches. An unobserved branch has no automatic transfer contract.

All 180 of the lead's absent names remained absent in FINAL5 seed 1. Only `end_flight` appeared in the extended sample, once in FINAL5 seed 2 for resolution of a flight after clock expiry.

### Register answers

The [item register](cx/CLASSIFY.md) keys the following answers to the audit IDs. [Detailed checks](cx/DETAILS.md) and [executable numerical extracts](cx/NUMBERS.md) cite live mechanisms. The [measurement tables](cx/MEASUREMENTS.md) include sample sizes and the raw joins in [measured.json](cx/data/measured.json).

|Area|Independent check and location|
|---|---|
|BM|[Body standards and release heights](cx/DETAILS.md) and [motion distributions](cx/MEASUREMENTS.md). 144 carrier samples reached half current top speed. 12 met or exceeded nominal lateral acceleration. None of 143 tackles had that same-carrier proxy in the preceding 300 ms. This cannot identify how many tackles a different turn model would prevent.|
|RT|[All submitted consumer sites, signed decision effects and kernel slots](cx/CONSUMERS.md). [Live overrides](cx/DETAILS.md) include flat grip resistance. The CX adapter checks 44 athletes, independently stored ratings and 43 belief records per athlete. Missing values stay absent.|
|FN|[Configured values and mentions](cx/CONSUMERS.md), [force and timing ledger](cx/DETAILS.md), [travel per perception and decision interval](cx/MEASUREMENTS.md). Of 224 module constants, the 175 reported positives have reached mentions. EB7 adds mentions for 18 of the other 49. A mention does not establish which fallback value was used.|
|PM|[Velocity residuals by sighting gap](cx/MEASUREMENTS.md) and [exact-body and signal leaks](cx/DETAILS.md). The [constructed case](cx/data/cases.json) hides a tall target's foot while the head ray clears the shorter body. Delivered teammate signals coexist with the null general sharing path.|
|BT|[Trajectory, height and technique choices](cx/NUMBERS.md) and [fatigue at release](cx/DETAILS.md). The [bounce case](cx/cases.py) scores two during live play. The same finishing flight ends on ground contact without scoring.|
|CN|[Unit and mass ledger, grounding, attempt and landing definitions](cx/DETAILS.md). [Hit-stick joins](cx/MEASUREMENTS.md) pair the same athletes over one decision interval. Unmatched impulses are missing observations.|
|KA|[Position and save inputs](cx/NUMBERS.md), [arrow range and target velocity changes](cx/MEASUREMENTS.md), [freeze and protection authority](cx/RULES_MAP.md). Freeze and immunity match §9.3. The separate loose-acquisition guard has no authority there.|
|RR|[Rule and test crosswalk](cx/RULES_MAP.md) marks multiple layers, fixed numbers, unused configuration and gaps. Differences include the legacy dribble path, four-player line check, tip-in valuation, grounding location, head-contact detection, loose acquisition guard and charging an intended receiver as a carrier.|
|AT|[Coach decision splits](cx/CLASSIFY.md) and [public inputs and outputs](cx/STATE.md). FINAL5 seed 1 had zero calls and zero review events. [EB7 dispatch](cx/ACTIVE_PATH.md) shows the active ATLAS path.|

### Rules and open decisions

[Rulebook 1.1](../../BEASTBALL_RULEBOOK.md) and the frozen registers came from `claude/hp002-audit` at `41608b745532cd62b56ce09197c0553094201482`. Only §13 supplies the [rules data](../../engine/rules/section13.txt), 36 rows and 83 named numerical values. A source test covers the ordering and units. Legacy rules found in Native have no authority to add constants.

Section 14 records the same-day answers to six items flagged open in the brief. The book permits tip-ins valued from the last offensive touch, retains the four-point band, specifies four set on the line including S, three OT freeze points, the current ball until the lab reports, and a roster of 22. These are explicit data or documented open implementation choices. CX-1 makes no independent ruling on any of them. It has no dribble action. The three-metre release and in-mouth carried crossing retain the book's seven-point classification.

The external Ala Keeper record (11.41 ft, 568 kg) remains unaltered. The desired long-shot conversion, eligibility of toss-ins and period starts for calls, and coaches as roster people remain unspecified. The CX data model permits future configuration. No selection or calibration assumed an answer.

### C1 state, arithmetic and checks

[State contract and field sources](cx/STATE.md) and [C++ declarations](../../engine/include/cx/state.hpp) cover ten body segments, 3D motion and balance, travel/torso/gaze rates, jump and pose transitions, per-rating uncertainty for each other athlete, ball material, 3D field, release parameters, public coach interface and flat player and coach weights. Unauthored workbook abilities are unset. No state field imposes a tactical range cutoff. Future ability updates use observed evidence. The initial practice and league priors still need specification.

The [wire contract](cx/STATE.md) separates the exact Python state-hash input from a versioned CX extension with explicit defaults. The full digest covers both. The 25 captures per game include live, dead, loose, airborne, contact, scrimmage, snap-40, freeze and a pending call. This verifies transport and reference geometry. It does not serialize every Python continuation or run an athlete decision.

IEEE-754 binary64, round to nearest even, no fast math, no contraction, MSVC strict. Ordered arithmetic, square root and MT19937 use exact checks. Transcendentals across different math libraries need case-specific tolerances. The [stream test](../../engine/tests/rng.py) also checks Gaussian cache restoration, negative and multiword integers, UTF-8 and embedded NULs. The seven methods are random, uniform, gauss, gammavariate, getrandbits, choice and shuffle. Snapshot hashes use SHA-256 and CPython string seeding uses SHA-512.

|Independent scenario|Specification|CX|Python comparison only|
|---|---|---|---|
|air-001, landing x/y in m|111.99514765, 16.92641106|111.99514513, 16.92641068|111.98832644, 16.92538014|
|§9.3, hit at 12,345 ms, thaw and immunity end in ms|17,345 and 27,345|17,345 and 27,345|17,345 and 27,345|

The flight test uses a 2.25 m release at 51 m/s, elevation 0.21 rad, azimuth 0.15 rad. Independent RK4 at 0.1 ms and CX at 1 ms differ by under 0.003 mm horizontally, inside the 1 mm component tolerance. Python's x differs from the independent calculation by about 6.82 mm. This is an intended comparison of integrators. [Benchmark](cx/BENCH.md) at `cd374be` measured 86,396 Python and 214,586 bound CX proof steps/s on predecoded inputs. A step here means 44 zone checks and one goal aperture. [Build and reproduction commands](../../engine/README.md) include both verification modes.

## Proposals for review

### Classification

|Area|Items|KEEP|REBUILD|NEW|
|---|---|---|---|---|
|BT|11|1|9|1|
|BM|15|0|11|4|
|AT|12|1|10|1|
|CN|14|0|14|0|
|FN|12|2|10|0|
|KA|14|5|9|0|
|PM|10|2|7|1|
|RT|10|1|8|1|
|RR|10|4|5|1|
|Autonomy|54|1|53|0|

The nine technical registers total 108 entries including RR-05b, with 16 KEEP, 83 REBUILD and 9 NEW. Size is the number of audit items. The 54 autonomy findings overlap these areas. Their sole KEEP is #53, a reported false positive where the patch already removes the off-ball limit. Each KEEP applies only to the identified operation. Plans, restrictions and historical calibration do not follow it into CX.

The [starred entries](cx/CLASSIFY.md) qualify the lead's findings. RT-03 has active flat resistance despite the early return in another contact path. PM-09 has specific teammate signals. BT-08 distinguishes live and finishing flight. KA-02 has a set/save choice alongside positioning. KA-08 adds Bow Accuracy yaw at the installed release. KA-12 separates the loose-acquisition guard from thaw. The proof uses the KEEP geometry functions and independent SPEC scenarios for the throw and rule. A shared air-drag law does not imply parity for either integrator.

### Suggested CX-2 order

1. Lock event ordering, input units, rule witnesses, identity and the initial ideal-spec tests with the lead. Make public coach state and athlete evidence separate inputs from the beginning.
2. Build the universal body, locomotion and timing labs around independent speed, acceleration, deceleration and agility. Measure gaze and torso motion and derive eye and hand positions.
3. Run the throw lab for material, release height, speed, arc and accuracy. Use its results for one airborne contest covering catches, saves, jump balls, swats and blocks. Then test ground contact, load and balance.
4. Add delivered perception, uncertain knowledge of others, contact outcomes and open decision menus. Apply rating error only to choice quality. Verify against the agreed SPEC cases before bringing in coaching and orchestration.
5. Calibrate in the compiled match engine. Fill tendencies last.
