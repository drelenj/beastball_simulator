# Rules and referee audit (lead) — engine against canon

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, config FINAL5_K10, patched kernel.
Canon sources used: `audit/HP-002_RULEBOOK_RATIFICATION_2026-11-14.md` (Rulebook Draft 1.0 ratified 14 Nov, with addenda), `audit/HP-002_CANON_RULINGS_2026-11-14.md` (S-1..S-13, D-1..D-9), `RULES_FLOW_v0.3.md` (timings and distances not changed since, per S-12), and the owner's later rulings in the lead's records (carry 7, 3 tackles, Archer budget, Keeper Zone, boundaries, pre-snap, no dribble, and others).
Rules code: kernel `core_src/engine.py` (patched), then `native/rules.py` (replaces `foul`, `goal`, `freeze`, `add_score`, `offside`, `release`, ...), then `native/rulebook/*.py` (`discipline`, `scoring`, `archery`, `authorities`, `review`, `zone_residence`, `period_start`, `formation`, `substitutions`, ...), installed in that order.

## RR-00 The rulebook itself is not in the repository (blocking for the spec)
The ratified Rulebook Draft 1.0 was a document outside the repo; the repo holds only the ratification summary, the canon rulings register and RULES_FLOW v0.3. Many rules are therefore checkable only against summaries. CX needs one canonical rulebook file in the repo (the owner's document, with every later ruling folded in) as the specification and the source of every rule number.

## Findings

### RR-01 Three rule layers replace each other (CONFIRMED; architecture)
The same method is replaced up to three times (`foul`: kernel engine → `native/rules.py:270` → `native/rulebook/discipline.py`), and layers disagree in their own numbers: `rules.py` scores every goal as a flat 2 and a full award as 2 (`rules.py:287, 309`); the rulebook layer then applies banded scoring, carry 7 and the full award 3 (`rulebook/scoring.py`, `discipline.py:63`, `authorities.py:127`). The final behaviour is canon, but only because the last layer wins. CX: one rules module; one source for each rule number (the rulebook file, RR-00).

### RR-02 Immunity after a freeze is 15 s; canon is 10 s (CONFIRMED; defect)
The kernel freeze sets `freeze_until = now + 5000` and `immune_until = now + 15000` (patched `engine.py` `freeze`). The ratified Archer limits give freeze 5 s and immunity 10 s. `native/config.py` holds `freeze_ms` 5000 and `immunity_ms` 10000, but nothing reads them. (Resolves KEEPER_ARCHER_AUDIT KA-12; the later 2 s / 3 m thaw protection is `rules.py:466`, and the freeze-recovery condition was dropped by the 18 Nov ruling.)

### RR-03 Dead or contradicting config rule fields (CONFIRMED; cleanup)
`arrows` 15, `freezes` 5 and `archer_budget` 'period' (10 arrows, 4 freezes) are overridden by the canon budget switch (5 arrows per possession, 5 freeze points per period, carrier 2; Nov 28). `freeze_ms` and `immunity_ms` are unread (RR-02). `injury` False (injury source deferred by owner, forced-injury hook only).

### RR-04 Dribble still in the rules (CONFIRMED; owner ruling)
One-dribble rule, second-dribble foul and re-catch exception remain (`rules.py:28, 172–199`); dribble is ruled out of the sport (BT-10).

### RR-05 A throw released within 3 m of the goal scores as a carry (CONFIRMED; canon, owner ruling 16 Dec 2026)
`rulebook/scoring.py` counts any release within `carry_release_radius_m` 3.0 of the goal as a carry (7 points). Owner ruling 16 Dec 2026: release within 3 m is the rule. A ball released within 3 m of the goal that scores is a carry goal (7), alongside the carried ball breaking the plane in the mouth (Nov 25–26). The engine is correct; CX keeps it (KEEP) with the 3 m radius as a rule number in the rulebook file.

### RR-06 Head contact only when intended (CONFIRMED; CN-01)
The head-contact injury and major are triggered only by a declared head or neck intent (`discipline.py:40, 67`); with no contact locations, accidental head contact cannot occur.

### RR-07 Conformance verified (no defect)
| Rule | Engine | Source |
|---|---|---|
| 4 periods x 600 s; first overtime 300 s, whole period; later overtimes sudden death, any score wins | `periods`, `period_seconds`, `overtime_seconds`; `rules.py` `add_score` ends the match in sudden death | S-1, S-4, S-5 |
| Breaks 2 / 10 / 2 / 3 min, 1 min before sudden death; ends exchanged | `breaks_ms` (120, 600, 120, 180 s), `sudden_break_ms` 60 s | Rulebook 1.0 |
| Timeouts 45 s, 2 per half, 1 in overtime; default timeout policy | `timeout_ms` 45 s, `authorities` triggers | Rulebook 1.0, Nov 14 |
| Discipline: major 120 s, DQ on second; minor exclusion 60 s from the fourth, DQ on fifth | `authorities.discipline` | Rulebook 1.0 |
| Minor fouls: offence count +1 (turnover at the limit); defence count −1; defensive minor at count 0 = half goal (periods 1–3), full award 3 (period 4, overtime) | `discipline.py:56–66` | Nov 1, S-13 |
| Offside at a scrimmage: procedural, 5 m and count ±1, no half goal | `rules.py` `offside` | D-8 |
| 3 tackles per possession; 30 s play clock, expiry a turnover | `tackles_per_possession`, `play_clock_ms` | Nov 27, Nov 28, S-11 |
| Scoring: carry 7; throws 2 / 3 / 4 under 10, 10–20, 20 m+; full award 3; own goal 2 | `rulebook/scoring.py`, config | Nov 25, Nov 16 |
| Goal: whole ball inside a semicircle of radius 3 m; depth 3 m | `goal_radius`, `goal_depth`, `geometry.legal_goal` | S-6, D-7 |
| Keeper Zone 20 m; ball in own zone 5 s; zone residence and unmarked fouls by team role; 5 m marking | `zone_radius`, `zone_residence_ms`, `zone_residence.py` | Nov 4, Nov 7–8, RB-3.5 |
| Keeper protected on offence in his zone, cannot score, cannot be frozen in his zone | `rules.py:217, 231, 308, 467` | Nov 7 |
| Archer: platform 5 m high, 5 m back; arrow 250 m/s, no cap; target rules; budget; illegal arrow spent and fouled | config, `rulebook/archery.py`, `rules.py:473–486` | S-7, Nov 7, Nov 11, Nov 14, Nov 28 |
| Review: one per half, two in overtime; call stands unless wrong by more than 5 cm | `review_tolerance_m` 0.05, `rulebook/review.py` | Rulebook 1.0, Nov 14 |
| Pre-snap and snap: neutral zone, snap hold until the snap has travelled 5 m | `neutral_snap_hold`, `formation.rb_hold_step` | Dec 5 |

### RR-08 For Codex to verify in C0 (not checked line by line by the lead)
Toss-in rules (crossing point, 3 m clearance, timings; toss timeout on the goal line spotted 5 m out); the zone-return violation (Nov 7–8); possession model and zone-clock resets (Nov 12); exact-tie rulings (Nov 8, Nov 11); First Hunt opening each period and overtime, Hunt false start retaken; Keeper Zone line-ups at scrimmages and the zone clock start (Dec 4); boundary rulings for carriers (Nov 26) and the carry goal in the mouth (Nov 25–26); substitution rules (dead-ball, unlimited; planned minutes with 0.6 / 0.75 backup); defender deflection credited to the shooter and own goals (Nov 16, Oct).

## Requests to Codex for CX-1 C0
1. Produce `RULES_MAP.md`: every canon rule (from the sources above and RR-08) mapped to the one place it is enforced in the final layer, with its test; mark any rule enforced in more than one layer.
2. Confirm RR-02 with a constructed freeze: immunity ends 10 s after the hit under canon, 15 s in the engine.
3. List every rule number held in code rather than config, and every config rule field that nothing reads.
