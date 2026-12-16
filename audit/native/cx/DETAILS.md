# C0 mechanism checks

## Evidence index

[MEASUREMENTS](MEASUREMENTS.md) contains real-game BM-06, FN-01, KA-08, CN-05, PM-01, AT-01 and AT-08 checks. [CONSUMERS](CONSUMERS.md) checks all sites submitted with RT, including dormant effects, signed scales and kernel slots. [RULES_MAP](RULES_MAP.md) covers RR, KA-12 and CN-09. Entries below concern the frozen tree. Use the installed Native wrappers and the five captured patched bodies. Neither the unmodified matching line number nor a module import proves execution.

## Body and motion

BM-11 comparison against the actual acceleration 12.5r, braking 16.875r and turning 16.25r m/s² and top speed 44.704r m/s in N/roster and patched c3_desired/move. Braking and turning share Agility there. An inactive library's calibration cannot be inferred from an equal scalar. These research files have no active gameplay implementation in the census.

|File stem or version|Defines|Agreement with active values|
|---|---|---|
|beastball_anatomy|Ten body parts, hand pose and head yaw|No corresponding segment forces in C3|
|anatomy_v02|Force-bearing attachment|No joint grip|
|anatomy_v03|Grip/ball retention|No ball-hand constraint|
|anatomy_v04|Anatomical contacts and grip failure|950/1200 N grip family differs from 2500 N|
|beastball_physical_standard_v1|Parameter and dimensional standard|44.704 and push 35 agree. Grip 10 N/kg, acceleration 16, braking 22, traction 2.4 and .65 kg ball differ.|
|v11|Hand stroke, performance tiers, grip skill|Additional multipliers absent|
|v12|Planar force, impulse and balance|No matching active force envelope|
|v13|Planted support with yaw/roll|No angular state|
|v14|Bilateral feet, finite replants|No corresponding plant law|
|v15|Swing and touchdown transitions|No matching support state|
|v16|Bilateral reaction and saturation|No matching force solver|
|v17|Transfer and muscle constraints|No muscle force in C3|
|v18|Ankle, knee and hip torque|No joint limits|
|v19|Joint sensitivity experiment|No joint solver|
|v20|Coupled physiological trials|No matching muscle, traction or joint scales|
|beastball_unified_locomotion_v30|Combined body and locomotion|C3 gait lacks this force chain|
|beastball_locomotion_v31|Rating-coupled unconstrained movement|Different from explicit C3 acceleration limits|
|v32|Validation of the acceleration profile|Oct 28 profile is the owner's design comparator. The 12.5r path does not implement its measured response.|
|v33|Fatigue and injury|Different reserve and no enabled injury source|
|v34|Speed band|Same band objective, different force and support model|
|v35|Fluid arc cutting|No contact-duty correction to C3 turn acceleration|
|v36|Brake cone and force correction|No corresponding correction to 16.875r|
|v37|Intensity control|No counterpart in C3|
|locomotion_bridge_v1|Adapter for separate locomotion trials|No installed adapter|
|body_requirements_v34|Physical requirements from speed profiles|No such limits in C3|
|cut_standard_options|Alternative cut constraints|No selector or identical law|
|throwing_v1 and throwing_v1_before_split|Separate throwing model and its precursor|Neither supplies the actual launch solver or material|

The Oct 27 physical standard is the comparison for mass-scaled grip and push, with the later 5.2 bracing ruling overriding early research values. The Dec 16 scaling decision supersedes taking any old acceleration constant as fixed. The 1.3r jump enters hurdle and Keeper motion only. No supported separation of how many tackles were caused by slow turning exists in the observational data.

## Contact force and timing ledger

The complete assumption values and mentions are in CONSUMERS. This ledger gives units. Only explicitly mass-normalized forces use N/kg. The dimensionless multipliers below are independent of units. None except the noted comparisons has a directly interchangeable coefficient in Standard v1.

|Source|Physical units and rates|Normalization and physical-standard comparison|
|---|---|---|
|Patched match DEFAULT_ASSUMPTIONS 16, c3_contact_kick|10 ms substeps, normal restitution .1, loading .15 s, brace 2 m/s, shock 6 m/s × (.5 + Balance), rearm .3 m, traction .8|J in N·s from closing velocity and reciprocal masses. Traction force scales with mass via μmg. Standard v1 μ 2.4, later ruling 5.2.|
|17, c3_holds_kick|Grip gain 4/s, resist 1/s, slip 2/s at 4 m/s reference, overload 4/s for .15 s|Absolute 2500 N × (.5 + Strength) vs physical_standard_v1 10 N/kg scaled by ability and technique. Equal base only at 250 kg. Resistance flat .70.|
|18, c3_rho, c3_rate|Topple 1 s, recover 1.5/s. Half-base .2, high/low .70/.45 body fractions, lower leg factor .60, holder load .35|Moment N·m divided by restoring mg × base, no foot solution.|
|19–21, descent and escape|Grip threshold .30, majority .50, matching restraint 1 vs .30, risk .50, foul shock .05, slide .8, stand .8 s below 1 m/s, descent .5 s, contain and descent windows 2 s each. Pin .5, tuck delay fraction 1, behind 15°|Escape base 2500 N absolute, scaled with Strength, effort, fatigue, Balance, load and legs. No independent mass-scaled escape standard. Old slowdown .5 and 8° error terms superseded.|
|Wind-up and brace|Strip hazard .12/s × Tackling × (1 − .6 × Ball Handling), upper wind-up ×4, brace ×.35, carrier-move modifiers|Probability over elapsed time. No impact force at the ball.|
|R/handoff_block sustained|Push 35 N/kg, initiation and hold slack .45/.75 m, leverage .20/.72, cap 2500 ms, equal band .42–.56, damping 14/s, double cap 1.85, drive-back .50 m|35 matches Standard. Force uses mass. Bull multiplier 1.12.|
|Same, shed and shock|Mirror .24 s, clearance .55 summed radii, burst 3 m/s, rip/swim/spin 1.38/1.52/1.45, balance load above 8.5 m/s² at .55/s per excess m/s²|Heuristic thresholds. No grip-by-limb comparison.|
|Same, off-ball and hit-stick|2 m range, off-ball cooldown 850 ms, push .09 s, stab .05 s, hit load .11 per m/s closing. Contact epsilon 1e−6 m, near aim .08 m|Shove impulse uses mass-scaled push. Hit response is a separate Δv, see measured joins.|
|N/contact_layer decisions|.42 s contact horizon, .15 s minimum dodge, offset 2.8 m, brace .55, engage/help/pin 4.2/4.5/6 m, hit threshold 4 m/s. Block 2.6 m, tangent 2.2 m, off-ball 1.65/1.85 m, contest 5 m, obstruction .35, step away 2.4 m|No per-kg forces. Missing estimates can use 226 kg and 2.39 m. These are policy numbers.|
|R/carrier_moves|Stretch 200 ms, .9 reach, 1 m lead. Stiff-arm uses μmg × .15 s. Truck compares strength-weighted momentum with grip × .15 s.|Body-mass-dependent momentum, N·s, historical absolute grip.|

CN-09. In the patched kernel a grounding needs hold load share ≥.5 and grip ≥.3 for tackle attribution. N/rules.tackle emits tackle_count and preserves ball x,y before go_down. Placement uses x on the centre line within the end clamps. It does not reconstruct first limb contact. TackleWitness observes the installed c3_contain hook. A published c3_hold_start intersected with a takedown drive before the hold ends is one attempt. Mere containment, rollback probes, hit-stick decisions and later repeat drives do not add attempts. A make requires carrier_grounded plus matching actor/target tackle_count within 1 ms. CN-11 has no separate landing-contact law. Overlap, airborne availability and the normal collision rules govern play.

## Ball, height and release

|Site|Decision and fixed quantities in the frozen tree|
|---|---|
|N/cognition, cognition_v3, cognition_rb3 and play_options|Ordinary 3–30 m, restart 4–34 m, quick 22 m, Archer response 3–20 m, default shot horizon 32 m. These belong to policy paths. JET compares .62 body hand height and the exchange, else short toss horizon .35 s with .24 s aim and speed 1.04d/.24 + .2. Quick delivery caps at 48 unless speed search is active, with lead denominator at least 18.|
|N/ladder.pass_target and throw_speed|Default ladder requests min of safe speed at .4 miss and 90% nominal security, 80, half current arm and max(35,62.5856,d/.25). Primitive alternative clamps d/.4 above 10 and under the cap.|
|N/prism_core passing, N/prism_registry|Nominal pass. Fast, loft, bounce and wait use 1.6/2.4/.1075/1.6 m. Historical factors 1.20/.88/1.10/1, overridden by pass_speed. Bounce aims two thirds along. Wait half reaction-adjusted decision interval. Passing legacy ranges .20 speed and .8 m arc.|
|N/cognition_rb3 shot_plan and finishing|dy −2.4…2.4 in .6 m, finishing also ±2.65, ±2.8. z .4/1.2/2 m. .1075 radius, .3 edge and minimum margin. Keeper proxy .62H and .9 reach. Default shot speed min(80,.5 max).|
|N/throw_search for E, N/pass_range|Feasibility origin .62H or 1.6, 1.6 m pass target, .05 m search floor. Integer speed bracket at 45°, exact solve outside. Pass candidates min(top,max(10,d/.4)), receiver-safe or full. Shots .5 and 1 × max over admissible grid. prepare rewrites speed and target. Still low root.|
|N/attack_options and play_options|Route/role targets and JET. They feed passing or exchange. No separate upper-root motor. R/formation forecasts snap from spot and snapper hand to designated receiver hands.|
|N/port admission 594–596 and release 701–741|Held ball xyz for open play, restart spot at taker hand height (.62H reference), bounce at .1075. Nominal angle and technique go to motor, no shoulder/foot alternative. A held origin and a desired target height are different inputs.|
|R/ball_material.launch_for and substrate|Brackets −1.2 rad to π/4. Installed material overrides old .015 drag argument. 5 ms stepping, 9.81 m/s² gravity, quadratic drag .0005/m, horizontal kept .44, vertical restitution .6, transition to roll below 2 m/s, rolling deceleration 3 m/s². No spin.|
|R/port.archer_motor|Platform body z + .72H, target height 1.6 m. Lead includes time since decision and distance/250. Arrow gravity 9.81. Installed yaw draw is uniform ±(1 − Bow Accuracy), even though the older base port alone suggests otherwise.|

BT-04. R/fatigue_rotation.apply_output scales technique rating r by 1 − .30(1 − reserve)(1 − r). This includes kernel passing (Throw Accuracy), with recalculated base error, and Touch through execution_rating or technique at release. At r=.70, reserve=.50 gives .6685. Maximum throw speed multiplier is 1 − .40(1 − reserve). N/port uses independent uniform pass-speed modulation ±.08(1 − Touch)/.3 under pass_speed, Touch pitch ±2(1 − Touch)° and yaw ±√3 × base × release speed/67°. No rated cross-body rotation or inherited COM velocity. BT-08 [cases](data/cases.json) uses a shot 9 m out at 1.5 m, horizontal speed 40, vertical −12 m/s. Live play bounced then awarded 2. Clock-finishing flight stopped on ground with 0. The own-side exclusion in the finishing branch alone does not establish a blanket ban through every live bounce.

## Observation and specialists

PM-03. In [cases.py](cases.py), eye 1.8 m, blocker 5 m along the ray, height 2 and radius .45, target 10 m along and height 3.2. Feet hidden, head visible. The body-tracking sample uses the former. PM-06 exposure points in R/port are initial team_catching and team_spans and ladder_data (82–83, 274–277), visible_bodies and indicators captured per visible ID including rivals with exact reach/height rounded to four decimals (228–257), known teammate speeds on observed tracks and acceleration/braking upon received call (297–302), and the older all-active body_reach fallback (410). These are actual body quantities even when delivery is delayed. Own registry, control duration, hold, tactile feedback, calls after delivery, assigned own jobs, public budgets, clocks and zone times are legitimate distinct channels. No direct opponent private menu, coach choice or rating vector found in the installed view. M2 is null but the explicit communications exist. The platform bypasses ordinary occlusion. KA-07 retains the workbook unchanged, including the flagged Ala body pending confirmation.

KA-02. N/cognition keeper_decide uses own goal, attack sign, ball belief position and shot course, reads lateral and vertical speeds with factor 1 − .25(1 − Anticipation), limits depth to 1–4 m from one quarter Euclidean ball distance, offsets y from 50 with Goalkeeping effect scale .5. N/cognition_rb3 tests freshness and projects up to 3 s at .01 s resolution within −2…102 to goal crossing. PRISM keeper_options also considers a 2 m centre set, value 1, save 1.15 + .6 min(window,.6), positioning shift .3 min(3,gap). N/port motor uses own velocity, braking, .2 s times 1 + .65(.70 − Reflex), plus .1 s above the set speed where applicable and advances estimated course by elapsed time. b1/emergence_intents.plan_keeper_motor uses sampled ball path, hands near .62H, first available hand solution .95 × .9 reach with .5at² movement allowance. Dive search from .1 s, lead max(0,t−.25), push limit √(2a × .4H), jump limit √(2g × jump height), .3H extension and lean bounds, joint elliptical budget and residual reach check. See executable extracts in [NUMBERS](NUMBERS.md) for the precise branch inequalities and defaults. These numbers are observations of Python only.

## Active-read corrections

* RT-03. Awareness and decision_speed write next_decision in c3_move. The independent Native scheduler is the live cognitive clock. The older move_players branch returns into C3 before its duplicate write. decision_speed appears in c3_desired collision braking, c3_run and c3_holds_kick post-event timing, c4a_shares, c3_driven and c3_no_time. In catch_contacts flat awareness changes reaction time. The probability tail of advance_ball is legacy. Grip resistance in c3_holds_kick is active even though player_contacts returns early. The signed RT-07 ledger is in CONSUMERS.
* FN-07. The no-call list is consistent for the old Catching parameters, controller, Keeper depth and confrontation settings, drag, restitution, draw and restraint knobs. A configured Keeper attempt margin of 1.5 m is not passed to plan_keeper_motor. Its function default .35 m applies. Effective set speed under universal_set_speed is .4 × braking, and reflex_gain multiplies the .2 s delay by 1 + .65(.70 − Reflex). Of 224 module constants, the 175 positives have reachable mentions. E adds mentions for 18 playing and coaching constants from the 49 FINAL5 negatives. In particular a reference to N0 in a method does not mean that the fallback 5 was used in an EB build.
* PM-06. R/port.view 329–368 uses actual carrier identity for job assignment, may supply an exchange handler the assigned runner from the current captured frame before normal latency, and supplies the snap-flight assignment. These signal and timing exceptions are separate from the numerical rating leaks. The registration of exact speed and drive is gated by tracked team identity, with drive delivered on a call. The speed source remains an exact nominal value. No direct hidden opponent intent field identified.
* KA-02. The ball's lateral offset is multiplied by depth/max(distance,.01) before the Goalkeeping term. No or stale belief means hold. A predicted crossing keeps the prefix through crossing, with intercept end rounded up to ms. Save motor subtracts elapsed time since capture, waits for fresh evidence after each release or course change, and uses the constants above. EB-specific menu and settle branches are recorded separately in NUMBERS.
