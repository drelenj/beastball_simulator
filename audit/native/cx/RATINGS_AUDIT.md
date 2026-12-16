# Ratings audit (lead) — what every rating actually does

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, default config FINAL5_K10, soak roster `audit/native/soak/ratings-0.4-k10.xlsx` (sheet "All 712 Players").
Purpose: input to CX-1 C0 classification. For each rating: is it loaded per player, what reads it in a real match, what it changes, and whether that use fits canon and the standing principles (ratings are the only knobs; decision ratings measure quality, error width 0.75 x (1 − r), not tendency; no position-only constants).

## Method

1. **Loading**: `load_nbl_workbook(DEFAULT_BOOK, teams, technical='explicit')`, exactly as `audit/native/soak/run.py:119` does, for Garvian Guardians and Ala Apex (44 players); per rating: spread and source tag.
2. **Engine values at kickoff**: built a FINAL5_K10 match (`Build(1, cfg, rosters).create()`) and read every athlete's kernel slots (`p.a.*`), `native_individual` and `native_registry`.
3. **Consumers**: an AST scan of `native/`, `b1/`, `core_src/` (tests and `oracle/` excluded) for every rating name and its kernel alias (`maximum_speed`, `braking`, `turning`, `jump_height`, `endurance`, `decision_speed`), mapped to the enclosing function, crossed with the functions called in one full profiled FINAL5_K10 game (seed 1, 68–141, trace `52ff11dc…`, identical to the pinned reference). Raw output: `ratings_consumers.json` beside this file ("ran" = the reading function executed in that game). Then each running consumer was read.
4. Caveats as in `BODY_MOTION_AUDIT.md`. Correction made after the fixed-numbers pass: the consumer scan now reads the patched kernel source captured from a real FINAL5 build (`patched_core_FINAL5/`), not the files on disk. Patched `core_src` is compiled under original names, and `native/port.py` swaps several kernel methods for lambdas at runtime. Generic names (`speed`, `touch`, `passing`, `acceleration`) also match unrelated code; those were read by hand.

## Loading result (soak roster, explicit mode)

All authored columns load per player: the nine physical ratings, Vision, Awareness, Clarity, Focus, Reaction, Instinct, Anticipation, Playmaking, Defending, Zone Coverage, In Air and Live Ball Pursuit, Passing, Finishing, Evasion, Takedown, Reflex, Tackling, Blocking, Ball Handling, Throw Accuracy, Touch, Catching, Juke, Spin, Hurdle, Stiff Arm, Truck; Goalkeeping for the 4 Keepers, Disruption and Archery Accuracy for the 4 Archers. Flat by design: legacy names `carrier_duel`, `defender_duel`, `judgment`, `marking`, `zone_reads`, `motor_control` (0.70 default; see RT-02) and `contact_resistance` (0.784 neutral; see RT-03).

## Rating table

Kind: PHYS = physical effect; PERC = perception; EXEC = execution of an action; DQ = decision quality (Menu error width); PREF = shifts what the athlete prefers (a tendency); INERT = loaded, no effect.

| Rating | What reads it in a match | Kind | Note |
|---|---|---|---|
| Speed | `maximum_speed` = 44.704 x rating (`roster.py` speed_mps); fatigue scales it (.70 + .30 x reserve) | PHYS | ok |
| Acceleration | `acceleration` = 12.5 x rating m/s²; fatigue (.55 + .45 x reserve) | PHYS | scale: BM-06 ruling |
| Agility | braking 16.875 x, turning 16.25 x (m/s²); steering precision `movement_aim` 6° x (1 − agility) (`individuation.py`); shed-spin value (`contact_layer.py:434`) | PHYS, EXEC | scale: BM-06 |
| Strength | contact forces, push, truck, stiff-arm, archer draw time | PHYS | ok |
| Balance | contact balance load, get-up time | PHYS | ok |
| Jumping | `jump_height` = 1.3 m x rating: hurdle and Keeper launch only | PHYS | BM-07, BM-14 |
| Throw Power | `native_max_throw_speed` (`port.py:121`) | PHYS | ok; BM-03 frame |
| Stamina | `endurance` → fatigue reserve (`rulebook/fatigue_rotation.py:156`) | PHYS | ok |
| Durability | none in play (excluded from gameplay hash, `port.py:72–81`) | INERT | wear deferred by owner |
| Injury | none in play (same) | INERT | deferred |
| Vision | cone half-angle 90° + 30° x rating (108–119° each side for the roster) (`port.py:314`) | PERC | cone on travel heading, BM-01 |
| Awareness | radar radius 6 + 8 x rating m (`prism_registry.radar_radius`) | PERC | kernel slot flattened, RT-03 |
| Clarity | position noise SD .04 x (1.4 − .6 x rating) m, same at every distance (`port.py:315`) | PERC | RT-05 |
| Focus | memory under PRISM CORE: 20 + 8 x (rating − .70) tracks, 2.0 + .6 x (rating − .70) s retention (`port.py` `core_tracks`); age drift bypassed in FINAL5 | PERC | corrected; PM-04 |
| Reaction | decision interval 300 x (1 + .4 x (.7 − rating)) ms (`port.py:277`): 268–313 ms on the roster | PERC/DQ timing | RT-04 |
| Instinct | correction of remembered positions (`remembered_position`), turnover planning, one decision term (`cognition.py:548`) | PERC, PREF | RT-06 |
| Anticipation | forecast factor 1 − .25 x (1 − rating) on others' velocities (`prism_core._decide`, `missed_ball_pursuit`, turnovers) | PERC | ok |
| Reflex | commitment interval for evasion and takedown .55 − .35 x rating s; late maneuver blending; catch-hand timing gain; mesh timing | PERC/motor | ok; canon naming, RT-06 |
| Playmaking | DQ for its options; PREF in shot margin (`cognition.py:393`), exits (`cognition_rb3.py:810`), others | DQ + PREF | RT-07 |
| Passing (decision) | DQ owner for pass choices (`prism_registry.SUBAGENTS`); `pass_delivery` speed and arc | DQ, EXEC | name collision RT-08 |
| Finishing | DQ owner for shot choices and stretch | DQ | ok |
| Evasion | DQ for dodge, run through, brace, stiff-arm, truck; PREF terms `cognition_v3.py:110, 116` | DQ + PREF | RT-03, RT-07 |
| Defending | DQ; PREF mark tightness `cognition.py:520`, pursuit judgment `:530`, takedown threshold `cognition_v3.py:76–80` | DQ + PREF | RT-07 |
| Zone Coverage | DQ; PREF `cognition_rb3.py:863`; agent chosen when Zone Coverage > Defending (`prism_registry.select_agent`) | DQ + PREF | RT-07 |
| Takedown | DQ for wrap and takedown choices | DQ | ok |
| In Air / Live Ball Pursuit | DQ; PREF chase distance threshold `cognition.py:504, 506` | DQ + PREF | RT-07 |
| Goalkeeping | DQ for Keeper options; PREF `cognition.py:819`; selects the Keeper for penalties and replacement (`core_src/engine.py`) | DQ | RT-09 (corrected) |
| Disruption | Archer DQ; PREF value weights `cognition.py:359, 362` | DQ + PREF | RT-07 |
| Tackling | contact kernel grip and hold (`c3_holds_kick`, `player_contacts`); contact options | EXEC | ok |
| Blocking | block force and mirroring (`handoff_block.py:88, 98`), off-ball hands, stiff-arm | EXEC | ok |
| Ball Handling | release delay 250 x (1.35 − .5 x rating) ms; stretch reach; strip multiplier; exchange time | EXEC | ok |
| Throw Accuracy | yaw error base (`throw_error_base_deg`, `port.py:122`); kernel slot named `passing` | EXEC | RT-08 |
| Touch | pitch error 2(1 − rating)°; pass speed error ±8% x (1 − rating)/.3 (`port.py:707–721`) | EXEC | ok |
| Catching | catch security for everyone, Keepers included (`catch_contacts`, patched to `skill=p.a.catching` and `ladder.catch_capacity` by `native/substrate.py`) | EXEC | ok |
| Juke, Spin, Hurdle | maneuver execution: dodge gain, spin speed loss and angle, hurdle height (`prism_motion.maneuver`) | EXEC | ok |
| Stiff Arm, Truck | `rulebook/carrier_moves.py` | EXEC | ok |
| Archery Accuracy / Bow Accuracy | Archer aim and draw cycle (`port.py:604`, `rulebook/port.py:448`) | EXEC | ok |

## Findings

### RT-01 One loading mode is a silent different league (engineering)
`native/nbl_roster.py:30` `load_nbl_workbook(..., technical='ovr')` defaults to copying Opening-day OVR into eight technical ratings and 0.70 into every cognitive rating. Matches pass `technical='explicit'` (`audit/native/soak/run.py:119`, `audit/native/blitz1/trial.py:49`), so soaks are correct; the historical loader uses 'ovr' on purpose. Any new tool that omits the argument runs a flattened league without warning. CX: one loader, explicit columns required, no silent fallback.

### RT-02 Legacy rating names (no effect; remove)
`carrier_duel`, `defender_duel`, `judgment`, `marking`, `zone_reads`, `motor_control` load as 0.70 for everyone. Every active read goes through `owned_effect` (`native/cognition.py:18–23`), which uses the new rating whenever registry ratings exist, so these values never act. CX: drop the legacy names.

### RT-03 Kernel slots flattened for everyone (CONFIRMED; owner question on Evasion)
Under PRISM CORE, `native/port.py:112–118` sets the kernel's `awareness` and `contact_resistance` to 0.70 for every athlete ("physical coefficients"); `decision_speed` is 0.3 for everyone (`roster.py` `mapped_values`). Kernel consumers therefore do not vary by player:
- catch-hand reaction `catch_reaction_s x (1.3 − .6 x awareness)` (`catch_contacts`), with Reflex the only individual adjustment (`late_catch_gain`); (the older catch-probability term with awareness sits in a branch that `c1_catch_model` bypasses);
- resistance inside a hold (`c3_holds_kick` grip loss); the legacy `player_contacts` path is dead under C3 (CONTACT_AUDIT CN-03, CN-13);
- kernel re-grab delay `1000 x decision_speed` and kernel cadence (`c3_move:1301`).
Canon (Nov 23): Evasion merges Carrier Duel and Contact Resistance. In the engine Evasion only ranks choices after a commitment; the physical "breaking a tackle" side of contact resistance is flat. **Owner ruling (16 Dec 2026):** the physical component of breaking free is Strength and Balance with whatever physics is involved (mass, momentum, leverage); Evasion is the decision side only. CX: no flat resistance coefficient; holds resolve from Strength, Balance and body physics.

### RT-04 Reaction spread is narrow (calibration)
Decision interval 300 x (1 + .4 x (.7 − Reaction)) ms gives 268–313 ms across the two rosters (Reaction .59–.97), 264–336 ms over the full 0.4–1.0 scale: about ±12%. Reflex, by contrast, spans 0.20–0.41 s. Whether a 0.40 and a 1.00 thinker should differ by only 70 ms per decision is a calibration question for the C++ build.

### RT-05 Clarity noise does not grow with distance (perception)
Position noise SD = .04 x (1.4 − .6 x Clarity) m, about 2.6–5.6 cm, at any range (`native/port.py:315`, `prism_registry.clarity_sd`); the older distance-scaled noise (.04 + .002 x d) is bypassed. A player 80 m away is placed to within a few centimetres; velocities are finite differences of these positions. Clarity's ball-flight recognition (`PRISM.recognize`) and Instinct's velocity filter are skipped under PRISM CORE (`port.py:332, 338`, `not self.prism_core`). Real perception error grows with distance (angular resolution). CX: REBUILD perception error as angular, scaled by Clarity.

### RT-06 Instinct and Reflex naming (canon check)
Engine: Reflex = how late a motor response can still succeed (evasion and takedown commitment interval, late maneuver blending, catch-hand timing); Instinct = correction of remembered positions toward truth, turnover planning and one decision term. That matches the owner's Nov 23 consideration (rename the motor rating Reflex, move Instinct to inference), which the record shows as weighed, not ruled. **Owner ruling (16 Dec 2026): confirmed.** Reflex is the late motor response rating; Instinct is inference (pulls perception toward the true state).

### RT-07 Decision ratings also act as tendencies (principle conflict)
The Menu applies each option owner's rating as quality, as the standing rule says (`native/prism_core.py:90`, `spread = ERROR_WIDTH x (1 − rating)`). But `owned_effect` additionally shifts option values by (rating − 0.70) x scale, which changes what the athlete prefers, not how well he chooses:
`cognition.py:393` Playmaking raises shot margin (the owner called this a tendency, Nov 23); `cognition.py:504, 506` Pursuit ratings lengthen chase distance; `cognition.py:509` Playmaking; `cognition.py:520` Defending tightens marking; `cognition.py:530` Defending judgment; `cognition.py:548` Instinct; `cognition.py:819` Goalkeeping; `cognition.py:359, 362` Disruption weights; `cognition_rb3.py:369, 810, 914` Playmaking; `cognition_rb3.py:863` Zone Coverage; `cognition_v3.py:76–80` Defending takedown threshold; `cognition_v3.py:110, 116` Evasion. `cognition.py:435–436` (Playmaking leading a receiver) is closer to quality (accuracy of the lead) and may stay as execution.
**Owner ruling (16 Dec 2026):** tendencies are wanted eventually, as the last addition once everything else is set (especially newly emerged positions): individual player and coach behaviours that influence decision weights. Calibration is against a flat league that decides purely on belief and ability. CX: decision ratings are quality only; build a separate tendency layer (per player and per coach weights on decision values) as plumbing, with every athlete and coach starting flat (all weights neutral) and no tendency derived from a quality rating.

### RT-08 Name collision: two different "passing"
The kernel slot `p.a.passing` holds Throw Accuracy (`roster.py` `mapped_values`: `passing=r['throw_accuracy']`), while the registry's `passing` is the Passing decision rating. Both are read in active code. CX: one name per rating.

### RT-09 Keeper catching (CORRECTED in the fixed-numbers pass)
First reading of the unpatched kernel suggested Keepers catch with `keeper_skill` (Goalkeeping). The patched source that actually runs says otherwise: `native/substrate.py` replaces `skill=p.a.keeper_skill if p.role=='keeper'else p.a.catching` with `skill=p.a.catching` in `catch_contacts`, and swaps the kernel capacity for `ladder.catch_capacity`; the remaining Keeper-only quality line in `advance_ball` is in the legacy branch that `c1_catch_model` bypasses. So in matches Keepers already catch with Catching through the shared model, and Keeper reach multipliers were equalised (1.1 → .9). Goalkeeping is used for decisions and to pick the Keeper for penalties and replacement (`core_src/engine.py`), which is selection, not technique.
**Owner ruling (16 Dec 2026):** Keepers catch with their Catching rating. Current behaviour already matches; CX keeps it.

### RT-10 Inert by owner choice (record)
Durability and Injury are loaded and validated, excluded from gameplay (`port.py:72–81`): wear and injury are deferred. Kept in the record so CX reserves the hooks.

## Requests to Codex for CX-1 C0
1. Confirm or correct each "reads it" entry against function-level tracing (not line coverage).
2. For RT-07, list every `owned_effect` and `rating_effect` call on the active path with its sign and scale.
3. For the kernel slots in RT-03, list every kernel consumer of `awareness`, `contact_resistance` and `decision_speed` on the active path.
