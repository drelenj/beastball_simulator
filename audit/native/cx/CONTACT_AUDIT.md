# Contact and tackling audit (lead) — against the owner's contact rulings

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, config FINAL5_K10 (contact layer on, C3a/b/c kernel contact on), patched kernel (`patched_core_FINAL5/`).
Scope: collisions, holds and tackles, breaking free, strips, hit sticks, carrier responses, off-ball hand-to-hand, legality. Cross-references: BM-09, BM-10, BM-12, FN-02, RT-03.
Main code: patched `match.py` `c3_contact_kick`, `c3_holds_kick`, `c3_rho`, `c3_settle`, `c3_descend`; `native/contact_layer.py` (decision options); `native/rulebook/handoff_block.py` (blocks, off-ball contact, hit stick); `native/rulebook/carrier_moves.py` (stiff-arm, truck); `native/prism_motion.py` (juke, spin, hurdle); `native/rules.py` and patched `engine.py` `contact_legal`.

## Owner contact rulings checked
Rugby and gridiron model; who goes down in a big collision is physics (mass, velocity, centre of gravity); "from behind" only directly behind; a high wrap pins the arms, so a runner not already in his pass goes down or coughs it up; with enough strength and balance a carrier can loosen a grip and escape; grip force from the physical standard, not Pocket's 2.5 kN; ball spotted where it first grounds; bracing traction 5.2; push 35 N/kg; carrier chooses dodge, run through or brace; one defender can tackle in open space (strip from behind, ankle wrap, drag from behind); hit stick needs no grip and can ground him or dislodge the ball; holds by the 10 anatomy parts; off-ball contact only below the neck and above the hip, pushing and stabbing legal, pulling and gripping not, a breach is a minor; carrier wrap from the neck down; Judgment (now Takedown) decides contain or drive; a tackle attempt is an engagement with the carrier with intent to take him down; head contact removes a player for the period; contact layer on by default (Dec 6); breaking free is Strength, Balance and physics (Dec 16).

## Findings

### CN-01 Contact has no body location (CONFIRMED; BM-10)
Holds are `upper` or `lower`, chosen by the defender (`native/port.py:214–219`). Every legality check uses surface `torso` (`native/rules.py:220–222`). So the canon bands (off-ball contact between neck and hip; carrier wrap from the neck down) cannot be judged from where contact lands, and head contact is a foul only when the actor's declared intent is `head` (`rules.py:274, 496`; `rulebook/discipline.py:40`): never accidental, so the head-contact removal cannot arise from play. The canon's 10-part holds are reduced to two regions; the arm pin is approximated as an upper hold restraining hand releases, complete at grip 0.5 (`c3_rho`, `arm_pin_grip`).
CX: REBUILD on the anatomy module (BM-10): contact points on body parts, legality and injury from where contact lands.

### CN-02 Forces on two scales (CONFIRMED; FN-02 detail)
Holding: grip gain and loss rates, `grip_force_N` 2500 x (.5 + Strength) and `escape_force_N` 2500 x (.5 + Strength), absolute, not per kg. Bracing traction 0.8 (canon 5.2). Off-ball push 35 N/kg (canon). Tackle ratio in the legacy path uses Strength x sqrt(mass / 220). Rulings: Beastball scale throughout (BM-06, FN-01), strength is force per kg (Oct), breaking free is Strength, Balance and physics (RT-03).

### CN-03 Grip loss uses the flat contact-resistance slot (CONFIRMED; correction to RT-03)
Grip decays at `grip_resist_per_s` x (.5 + contact_resistance), with contact_resistance 0.70 for everyone (`c3_holds_kick`). The legacy `player_contacts` path listed in RT-03 is dead under C3 (it returns the C3 events at once). Prying free is otherwise physical as ruled: effort x escape force x (.5 + Strength) x fatigue x (.5 + Balance) x (1 − balance load) x legs, against the holder's grip force; beyond it the hands tear off.
CX: drop the flat term; resistance from Strength, Balance, mass and leverage only.

### CN-04 Strips are a random rate, not force on the ball (CONFIRMED)
While a lawful hold lasts, a strip is drawn at λ = 0.12 x Tackling x (1 − 0.6 x Ball Handling) per second (the "inherited Pocket 1.1" rate), x4 while an upper hold pins the arms in a wind-up (`strip_in_motion_factor`; matches the high-wrap ruling), x0.35 while the carrier braces, x the RB-3.18 multiplier (`c3_holds_kick`). A defender cannot choose to go for the ball (punch, rip), and nothing dislodges the ball without a hold, so "strip from behind" is only this hazard and a hit stick never dislodges it.
CX: REBUILD. Ball security as force on the ball and the carrying arm against Ball Handling and the carry pose (BM-09); going for the ball is a chosen action.

### CN-05 The hit stick is a hand formula that acts at a distance (CONFIRMED)
`rulebook/handoff_block.py:377–397`: fires when the gap is up to 2 m, before bodies touch; adds Δv = min(6.5, 0.45 x closing speed x mass-strength ratio) to the carrier and removes 0.35 Δv from the hitter regardless of their masses (momentum is not conserved); adds balance load 0.11 per m/s of closing speed x ratio. The kernel's real collision impulse is applied again when the bodies meet. No ball dislodgement (CN-04). Canon: no grip, knock him off balance to ground him or dislodge the ball.
CX: REBUILD. A hit stick is a chosen collision (line, speed, contact point) resolved by the collision physics, with dislodgement from CN-04.

### CN-06 Collision physics (record; scale)
Equal and opposite normal impulse with restitution; a braced, facing athlete takes a ground impulse bounded by traction (0.8, FN-02); each athlete's balance shock comes from his own velocity change against 6 x (.5 + Balance) m/s; legality decided separately from the approach (`c3_contact_kick`). Physics-first matches the ruling that physics decides who goes down. Thresholds are human-scale (FN-02 ruling).

### CN-07 Balance is a load abstraction (record; design decision)
Toppling moment over restoring moment (hold force x hold height / (mass x g x base half-width)) feeds a balance load over `topple_time_s` 1 s, recovering at 1.5 /s; the athlete goes down at load 1. Centre-of-mass motion, foot placement (the active gait model, BM-11) and leg drive do not enter. Acceptable as an abstraction; CX to decide whether the body model replaces it.

### CN-08 Contain, drive and controlled descent (record; matches canon)
Defender chooses contain, drive or hit stick (contact layer, Takedown decision quality); containing holders support part of the carrier's weight; a held carrier may choose a controlled descent. Matches the Nov 1 ruling (decision now under Takedown).

### CN-09 Tackle counting and spotting (CHECK)
A grounding counts as a tackle when holds supplied at least half of the load (`tackle_source_majority` 0.5) with grip of at least 0.3. Canon (Nov 25) defines a tackle attempt as an engagement with the carrier with intent to take him down; canon (Oct 28) spots the ball where it first grounds. Codex to confirm both in C0 (request 2).

### CN-10 Legality (record; one dependency)
Blindside: rear cone half-angle 15° (canon "only directly behind"), on non-tackle contacts, measured on travel heading (BM-12). Non-carrier grip, pull, hold or wrap is illegal and fouls as holding (`rules.py:221`; canon Nov 16 defence minor). Carrier wrap legal; head intent is a major. Contact-speed offences exist only in the legacy path (dead).

### CN-11 Off-ball hand-to-hand (record; scale)
Push, stab, hip-jockey, avoid (contact layer B4) with the canon 35 N/kg push. Ranges are fixed metres (contact 1.65 m, contest 1.85 m, ball contest 5 m, `contact_layer.py:33–36`). Canon (Nov 1) has landing contact governed by Motor Control with Focus; Motor Control merged into Agility (Nov 23). Codex to confirm whether landing contact exists (request 3).

### CN-12 Carrier responses (record; poses missing)
Dodge (2.8 m lateral step, minimum 0.15 s to contact, horizon 0.42 s), run through, brace (strip x0.35); stiff-arm and truck (`carrier_moves.py`); juke, spin, hurdle (`prism_motion.py`). The pose prerequisites in canon (juke needs Extended from Loaded, spin needs at least Exposed, stiff-arm excludes Braced; Oct 31) cannot be enforced without poses (BM-09). The fixed distances and windows are human-scale (FN-01 ruling).

### CN-13 Dead legacy contact (do not port)
Under C3, `player_contacts` returns the C3 events immediately, so its tackle-progress model (`tackle_rate` 1.25, leverage 1.1 / 0.8), its strip rate and its contact-speed fouls never run. `c3_region`, `c3_contain`, `c3_escape_effort`, `c3_withhold` are replaced at runtime by native choices.

### CN-14 Stale fallbacks (cleanup)
`contact_layer.py` defaults mass 226 kg and height 2.39 m when a value is missing (canon field mass 197 kg). CX: no silent body fallbacks.

## Requests to Codex for CX-1 C0
1. List every contact force, rate and threshold with unit and per-kg status (shared with FN-02 request 2).
2. Confirm CN-09: what counts as a tackle and a tackle attempt in the box score, and the spot after a grounding.
3. Confirm CN-11: whether landing contact exists and what governs it.
4. Measure CN-05: hit-stick count, gap at firing, and Δv against the collision impulse that follows, in a real match.
