# RB-3.44 Design: Sustained Blocking, Run Lanes, Lane-Reading Carrier & Quick Passing

## 1. Switches & Zero-Impact Guarantee
Four independent switches (all default **OFF**):
- `sustained_block` (physics, `native/rulebook/handoff_block.py`)
- `lane_plays` (play layer, `native/rulebook/plays.py`, `native/play_options.py`)
- `lane_reading` (carrier cognition, `native/play_options.py`, `native/prism_core.py`)
- `quick_game` (optional quick passing play + carrier read, `native/rulebook/plays.py`, `native/play_options.py`, `native/prism_core.py`)

Every check reads both `getattr(config/view, name, False)` and `name in config.rb333` / `view.paired_fixes`, so you can register the four names in `native/ladder.py:SWITCHES` (recommended, 1 line) or add boolean fields to `RulebookConfigV3` with `record()` pop-if-False. When all four switches are OFF, zero modified code paths execute and all existing trace/state digests stay byte-identical.

---

## 2. Formulas & Constant Justifications

### A. Sustained Block (`sustained_block`) — `native/rulebook/handoff_block.py`
**Why RB-3.17 blocks lasted 1 tick (100 ms):** `relationship()` zeroed `leverage` whenever `gap > radius + 1e-6` or `separating > 1e-6` (so a single C3 elastic bounce ended the block), and `drive_with_blocks()` only subtracted a fraction of `dv` without applying pushing force.

**Universal pushing force (canon `35 N/kg` standard, zero position constants):**
$$F_{\text{push}}(p) = 35.0 \cdot m_p \cdot (0.45 + 0.55\,\text{Strength}) \cdot (0.50 + 0.50\,\text{Blocking}) \cdot (0.60 + 0.40\,\text{Fatigue}) \cdot (0.75 + 0.25\,\text{Balance})$$

- **Engagement envelope:** `SUSTAINED_REACH_SLACK_M = 0.35 m` to initiate hand-fighting contact; `SUSTAINED_HOLD_SLACK_M = 0.55 m` to sustain legal arm-extension pushing; `SUSTAINED_MIN_LEVERAGE = 0.20`; `SUSTAINED_MAX_MS = 2500 ms` persistence across decision ticks while actively engaged.
- **No gripping / no pulling:** Never touches `match.c3_holds`, never emits `wrap`/`hold`, and returns immediately if `inward_intent <= -0.25` (a retreating defender is never pulled back).
- **Double-teams:** Multiple engaged blockers sum $F_i \cdot \text{leverage}_i$, capped at `DOUBLE_TEAM_CAP = 1.85×` the strongest single blocker (diminishing returns).
- **Force ratio $\rho = F_{\text{blk}} / (F_{\text{blk}} + F_{\text{def}})$:**
  - **Stalemate (`0.45 <= rho <= 0.55`):** Inward velocity damps exponentially (`STALEMATE_DAMP_PER_S = 14.0/s`), holding the line.
  - **Drive-back (`rho > 0.55`):** Net outward acceleration $a_{\text{drive}} = \min(1.15\,a_{\text{blk}}, (F_{\text{blk}} - F_{\text{def}}) / m_{\text{def}})$ pushes the defender along $-n$ (capped at `min(0.45 * v_max, 7.5 m/s)`), emitting `block_drive_back` at `0.50 m` outward displacement. Overwhelming shoves (`a_drive > 8.5 m/s²`) add balance load via `match.c3_add` (`0.55 /s` per excess `m/s²`).
  - **Overpowered (`rho < 0.45`):** Partial damping on defender; stronger defender drives blocker back along $+n$.
- **Lateral shed (Agility vs. Mirroring):**
  - `mirror_speed_mps(b) = turning * 0.24 * (0.55 + 0.45*Agility) * (0.60 + 0.40*Blocking) * (0.65 + 0.35*Fatigue)` (`1.25×` on double-team).
  - `defender_shed_speed_mps(d) = turning * 0.24 * (0.45 + 0.70*Agility) * (0.65 + 0.35*Fatigue)`.
  - Excess lateral drive integrates `shed_m += excess_lat * dt`; once `shed_m >= 0.85 * (r_b + r_d)`, the defender clears the shoulder (`outcome='shed'`, `350 ms` re-engage cooldown, `+2.5 m/s` tangent separation burst).

### B. Run Lanes (`lane_plays`) — `native/rulebook/plays.py`, `native/play_options.py`
- Variants: `LANE` / `LANE_IS` (`+4 m`), `LANE_OS` (`+12 m`), `LANE_IW` (`-4 m`), `LANE_OW` (`-12 m`), flipped on `mirror == 'M'`.
- Geometric one-to-one assignment (`assign_lane_jobs`, zero position constants):
  - **2 `LANE_LEAD`** (2 attackers nearest `lane_y`): lead upfield along `lane_y` and block the first defender entering the `±4.5 m` lane corridor.
  - **2 `LANE_DOUBLE`** (2 interior blockers nearest the lane mouth): both target the single most dangerous interior defender near `(line_x + 4*sign, lane_y)` so `sustained_block` sums their push.
  - **Remaining `LANE_SEAL_IN` / `LANE_SEAL_OUT`**: wall edge defenders *out of the lane* by setting `protected_point = (target.x, lane_y)`.

### C. Lane-Reading Carrier (`lane_reading`) — `native/play_options.py`, `native/prism_core.py`
- Evaluates the called lane (`LANE_CARRY`, if active) + 5 geometric rays at `dy ∈ (-8, -4, 0, +4, +8) m`, `12 m` upfield, using only belief tracks.
- **Value scaling (quality, not tendency):** Scored with the exact existing `RB.carry_value(view, opps, aim)[0]` (`CARRY_BASE + 0.6 * free_run_m`), plus `0.15 * (min(4.0, corridor_clearance) - 1.5)` and `+0.35` tie-breaker for an open (`>=5 m`) called lane. Inside `prism_core.carrier()`, when `routes` (near-goal points scale) is active, it passes through the exact same `continuation_points` / `carry_seven` transform as every other carry option. Because `Menu` uses `ERROR_WIDTH = 0.75 * (1 - r)` (`±0.225` at `0.70`, `0.0` at `1.00`), a `3 m` better gap (`+1.8` value) is chosen ~100% at `1.00` and reliably at `0.70`, while `0.40` makes realistic read errors—without adding any bias toward carrying over passing/shooting.

### D. Quick Passing (`quick_game`) — `native/rulebook/plays.py`, `native/play_options.py`, `native/prism_core.py`
- `QUICK` sends the 4 widest non-snapper/non-receiver attackers on `4.5–7.5 m` timed routes breaking outward away from the ball swarm (`QUICK_ROUTE`), while interior attackers protect (`BLOCK`).
- Within `QUICK_WINDOW_MS = 1500 ms` of snap control, `quick_pass_option` scores open (`sep >= 2.5 m`) `QUICK` receivers on `RB.pass_value()` + `0.90` rhythm value + `0.12 * min(4, sep - 2.5)` inside `prism_core.carrier()`.

---

## 3. Assumptions About Code Not Included in Bundle
1. **`native/rulebook/config.py` & `native/ladder.py`:** Add `'sustained_block', 'lane_plays', 'lane_reading', 'quick_game'` to `ladder.SWITCHES` (so `RulebookConfigV3(rb333=(...))` accepts them and `RulebookPort.view()` forwards them into `view.paired_fixes`).
2. **Play instantiation (`native/rulebook/port.py` or `scenes.py`):** Wherever `Play(...)` is constructed at `scrimmage_formation`, populate:
   - If `lane_plays` is enabled and `is_lane_play(offense)`: set `lane_y = lane_center_y(offense, mirror)`, `lane_call = (line_x, lane_y, sign, LANE_WIDTH_M)`, and `lane_jobs = assign_lane_jobs(attackers, snapper, receiver, spots, line_x, sign, lane_y)`.
   - If `quick_game` is enabled and `is_quick_play(offense)`: set `quick_routes = assign_quick_routes(attackers, snapper, receiver, spots, line_x, sign, goal_x)`.
3. **`test_rb344_blocking.py`:** Uses `run_match(seed=1, config=cfg, rosters=rosters, max_seconds=15)` — adjust the keyword if `run_match` uses `seconds=` or a different timeout argument in your runner.

---

## 4. What to Measure in the Start-of-Drive Lab (`audit/native/lab43/run.py`)
Add `LANE_IS`, `LANE_OS`, and `QUICK` against `FREE` / `MAN` / `BASE_ZONE` from `R-50` and `R-opp20`, comparing:
1. **Block engagement telemetry:** median & P90 `block_shed.duration_ms` (target: `350–900 ms`, up from `100 ms`), `block_drive_back` share (target: `20–35%` on strength/double-team advantage, up from `7%`), `outcome` breakdown (`stalemate` / `drive_back` / `shed` / `overpowered`), and zero `noncarrier_grip` fouls.
2. **First-play metres & points per drive:** whether `LANE_IS`/`LANE_OS` + `lane_reading` beats `BLOCK` against `FREE` swarm, and whether `QUICK` punishes `FREE` swarm (higher pass rate in `<1.5 s`, fewer late fumbles) while `MAN` counters `QUICK` — creating a real rock-paper-scissors triangle (`LANE` / `QUICK` / `BLOCK` vs `FREE` / `MAN` / `BASE_ZONE`).
