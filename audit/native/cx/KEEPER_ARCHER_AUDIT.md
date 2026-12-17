# Keeper and Archer audit (lead)

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, config FINAL5_K10 (`blitz_freeze_budget`, `blitz_archery_agents`, `keeper_interrupt`, `universal_set_speed`, `universal_unset` on), patched kernel.
Cross-references: BM-01, BM-08, FN-06, FN-10, PM-01, PM-02, PM-05, PM-08, RT-07, RT-09, and the RB-3.52 and RB-3.53 Keeper work.
Main code: `native/cognition.py:793–826` (Keeper and Archer decisions), `native/cognition_rb3.py` `keeper_decide`, `native/port.py` `keeper_motor`, `archer_motor` and command (`:590–795`), `b1/emergence_intents.py` `plan_keeper_motor`, `native/archer_cycle.py`, `native/blitz_archery.py`, `native/rulebook/archery.py`, `native/rules.py`, patched `engine.py` `freeze`.

## Keeper

### KA-01 Keeper sight and ball tracking (CONFIRMED; cross-reference)
Back to the field after retreating (BM-01) and ball velocity averaged across sighting gaps (PM-01) are the main causes of untouched long goals (RB-3.52: 308 of 364 with no ball belief; +4.5 m/s vertical bias). Fixed by gaze (RB-3.53) and the perception rebuild.

### KA-02 Positioning is one formula, not a decision (CONFIRMED)
Position = on the line from goal centre to the ball, depth clamp(0.25 x ball distance, 1, 4) m, lateral by the ball's angle, widened by a Goalkeeping preference term (`cognition.py:815–817`; RT-07). There is no choice between holding the line, narrowing the angle, coming out or sweeping, and nothing but the ball enters it (not the shooter's arm, other attackers, or passing threats).
CX: REBUILD. Keeper positioning as options valued in expected points, with Goalkeeping as decision quality only.

### KA-03 Anticipation works as a fixed bias, not imprecision (CONFIRMED; principle)
Before forecasting, the Keeper multiplies the ball's perceived lateral and vertical velocity by 1 − 0.25 x (1 − Anticipation) (`cognition.py:812–814`): at 0.70 he always believes the ball 7.5% slower than he sees it. The same fraction shortens every projection of other players (PM-05). A low rating therefore makes an athlete predictably wrong in one direction rather than less precise, which an opponent could exploit and which no real athlete shows. The standing rule for decision ratings is quality as error width; this is the perception and inference counterpart.
CX (lead default, behavioural): perception and inference ratings set the precision of estimates (unbiased noise whose width falls with the rating), never a systematic bias.

### KA-04 Keeper motor is Keeper-only (CONFIRMED; FN-06, BM-08)
Set and unset, push-off, extension, dive, parry and launch exist only for Keepers; FINAL5 already universalises set speed and unset. CX: dive, lunge, set and unset are universal motor options.

### KA-05 Keeper hands and parries (record)
Keepers catch with Catching through the shared model (RT-09, owner ruling). Parry restitution 0.35 and body restitution 0.30 are fixed (FN-06).

### KA-06 Keeper rules (record; matches canon)
Protected from contact on offence in his own zone, immunities only inside it (`rules.py:217, 231`); not eligible to score: a goal is disallowed when his own Keeper released or last touched (`rules.py:308`); cannot be frozen in his own zone (`rules.py:467`); 5 s ball-in-own-zone limit and the zone-residence fouls by team role (RB-3.5 owner rulings).

### KA-07 Keeper bodies (CHECK; owner)
FINAL5 K10 roster: Garvian's active Keeper 10.0 ft, 243 kg; Ala's 11.41 ft, 568 kg (height normalised around 10 ft with mass ratio kept, Dec 5 ruling). A 568 kg Keeper is 2.3 times the other's mass and about 2.9 times a field player's canon 197 kg. Owner to confirm this is intended.
**Owner ruling (16 Dec 2026):** the height range for all players is 6 ft to 12 ft, so the 11.41 ft Keeper is legal and his record stands (KEEP the K10 record). Heights outside 6–12 ft are invalid roster data. The 568 kg mass follows from the Dec 5 rule (mass ratio to height kept).

## Archer

### KA-08 Bow Accuracy changes timing, not where the arrow goes (CONFIRMED)
At release the arrow is aimed at the decided aim point plus the aim velocity x the time since the decision, at a height of 1.6 m, and launched on the exact ballistic solution at 250 m/s (`port.py` `archer_motor`). There is no execution error: the kernel's `arrow_error_scale` is dead (FN-07). Bow Accuracy only shortens the aim phase (`archer_cycle.cycle_ms`). Misses come only from the target moving differently after the decision and from perception error.
CX: REBUILD. Arrow execution error scaled by Bow Accuracy, worsening with fatigue and with time held at full draw.

### KA-09 Aim height and origin fixed (CONFIRMED)
Aim at 1.6 m for every target, not at the target's own panel band (panels are 0.2–0.8 of the target's height, patched `match.py` arrows); origin at platform height + 0.72 x the Archer's height (PM-02). CX: aim at the perceived panel centre of the body; origin from the body model.

### KA-10 Draw cycle and budget (record; matches canon)
Draw 1000 x (1 + .6 x (.70 − Strength)) ms, aim 800 x (1 + .6 x (.70 − Bow Accuracy)) ms, longest hold at full draw 4500 x (1 + .6 x (Strength − .70)) ms (`archer_cycle.py`, `blitz_archery.draw_limit_ms`): the universal cycle scaled by ratings (Nov 27). Budget 5 arrows per possession and 5 freeze points per period (3 in overtime), carrier freeze 2 points (FN-10; Nov 28). Times are human-scale (FN-01 ruling).

### KA-11 Legality and arrows in flight (record; matches canon)
Target: an opposing field player while his team has possession and team control, outside both Keeper Zones, eligible and not immune; Archer in his lane on the platform. An illegal arrow spends ammunition, draws a foul and has no flight (Nov 11). An arrow in flight at a change of possession is inert and spent; at a dead ball inert and refunded within the same quota (RB-3.4 and RB-3.5 owner rulings).

### KA-12 Freeze and immunity times fixed (CHECK; canon numbers)
Freeze 5 s and immunity 15 s from the hit (patched `engine.py` `freeze`), a 2 s protection within 3 m of a thawed player's recovery spot (`rules.py:466`), the freeze-recovery condition dropped (Nov 18 ruling). Resolved in RULES_REFEREE_AUDIT RR-02: the rulebook gives a 5 s freeze then 10 s immunity, so immunity ends 15 s after the hit, as the engine applies (no defect).

### KA-13 Three Archer decision agents share one rating (CONFIRMED)
The Archery → Disruption (carrier) and Suppression (off-ball) structure runs as ruled (Nov 27) (`blitz_archery.choose_groups`). The roster has no Archery or Suppression column, so both inherit Disruption (`blitz_archery.py:143–145`): three agents, one number. CX and roster: the three ratings authored separately.

### KA-14 Archers see everything (CONFIRMED; PM-08)
No cone and no occlusion from the platform. CX: same perception as everyone, from the platform.

## Requests to Codex for CX-1 C0
1. For KA-02, list every input and number in Keeper positioning and save planning (`keeper_decide`, `plan_keeper_motor`).
2. For KA-12, give the rulebook source of the 5 s freeze, 15 s immunity and 2 s / 3 m recovery protection.
3. For KA-08, measure arrow hit rate by distance and the target's change of velocity during flight in a real match.
