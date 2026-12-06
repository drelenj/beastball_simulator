# Beastball RB-3.46 Round 5 — Calibration & Defect Fixes (against `cb01aba`)

All changes live strictly behind the existing five default-OFF switches (`sustained_block`, `lane_plays`, `lane_reading`, `quick_game`, `contact_layer`). Zero switches-OFF behavior is altered; zero position-only constants; cognition reads beliefs only; all choices route through `prism_core.Menu`.

## Summary of Changes

### 1. D4 — `archer_cut` & `archer_handoff` Economic Valuation (`native/contact_layer.py`, `native/port.py`)
- **Root cause (Round 4):** `archer_cut` carried a flat bonus plus an agility tendency term (`anchor + 0.35 + 0.25 * agility`), firing 97 times vs 18 arrows released in 16 `R-50 BLOCK/FREE` drives, doubling tackles and violating *ratings = decision quality, never tendency*. `archer_handoff` similarly carried a flat `+0.48` bonus.
- **Fix:**
  - `native/port.py`: Tightened field-player `visible_windups` Archer cue to full draw (`draw_ready - 100 <= now < due`).
  - `native/contact_layer.py` (`archer_draw_response_options`): Removed all flat bonuses and removed `agility` from `Option.value` (agility now scales lateral cut geometry `cut_lat = 3.5 + 1.5 * agility` only). Valued `archer_cut` strictly as `anchor + freeze_gain - tackle_cost - progress_cost - escort_discount`:
    - `freeze_gain = 0.78 * hit_prob(archer_dist) * lateral_discount(lat_v)`
    - `tackle_cost` penalizes immediate-reach (`d <= 2.6 m`: `+0.55`) and actively closing defenders (`closing > 1.0 m/s`: `+0.42` / `+0.20`) without penalizing stalled/blocked defenders (`closing <= 1.0 m/s` outside `2.6 m`).
    - `progress_cost = 0.20` for sacrificing upfield drive.
    - `archer_handoff` valued strictly as `anchor + freeze_gain - handoff_cost` (requires open escort `m_sep >= 2.2 m`).
    - `archer_pass` valued as natural `pass_value + freeze_gain` with `arrival_clearance >= 1.2 m`.
- **Result:** On `R-50 BLOCK/FREE` (8 drives), `archer_cut` selections drop from `42 -> 2` (while remaining `15` in open-field `BLOCK/BASE_ZONE`), and 6-cell shared tackle-ended drives drop from `25.5%` (R4) to `6.2%` (below OLD `10.0%`).

### 2. D3 — Pass vs Carry Calibration (`native/prism_core.py`, `native/contact_layer.py`, `native/play_options.py`)
- **Root cause:** `carry_anchor` included boosted `evade` / `carry_goal` values; `carrier_contact_options` stacked `+0.05` (or `+0.20` when held) on top; and `lane_reading_option` scanned 5 unnormalized diagonal rays (inflating `free_run_m` via longer hypotenuse) with upward order-statistic bias over straight carry.
- **Fix:**
  - `native/prism_core.py`: Anchored `carry_anchor` on plain carries (`carry:`, `carry_diversion`, `carry_lane_called`, `carry_lane_gap`) rather than boosted `evade` / `carry_goal`.
  - `native/contact_layer.py`: Neutralized `carrier_contact_options` shift to `anchor` when unheld (`anchor + 0.05` when held) so contact-style choices never inflate carry above passes.
  - `native/play_options.py` (`lane_reading_option`): Normalized all 5 gap rays to constant `12.0 m` length (`dx_ray = sqrt(12^2 - dy^2)`), added a `0.04 * |dy| + 0.05` detour/baseline offset on non-called gap rays, and aligned `rank_score` with `menu_val`.
- **Result:** Shared-cell passes recover from `0.24` (R4) to `0.51` per drive across the 6 shared cells (vs OLD `0.58`).

### 3. Boundary Turnover Gate (`native/prism_core.py`, `native/contact_layer.py`, `native/play_options.py`)
- **Root cause:** `carrier_contact_options` and `archer_draw_response_options` were appended *after* `carrier_boundary` penalized boundary-risky carries to `LOST_POSSESSION_VALUE`, allowing `contact:dodge`, `contact:run_through`, and `contact:archer_cut` to bypass `carrier_boundary` near sidelines.
- **Fix:**
  - `native/prism_core.py`: Moved `carrier_contact_options` and `archer_draw_response_options` **before** the `carrier_boundary` guard so every carry/cut aim is checked by `boundary_risk(view, aim)`.
  - `native/contact_layer.py`: Forced `dodge_aim` and `cut_aim` to flip inboard when within `7.0 m` / `9.0 m` of a sideline, clamping `y` to `[6.0, 94.0]` / `[8.0, 92.0]`.
  - `native/play_options.py`: Clamped `lane_reading_option` candidate rays to `x in [4.0, 96.0]`, `y in [6.0, 94.0]`.
- **Result:** Shared-cell OOB rate drops to `11.7%` vs OLD `15.4%` (at or below OLD on 5 of 6 shared cells).

### 4. `QUICK` Interceptions (`native/play_options.py`)
- **Root cause:** `quick_pass_option` used stale unprojected opponent tracks, checked receiver separation at current position rather than projected catch point, allowed `>25 m` throws, artificially slowed `speed` to `24–36 m/s`, accepted `margin >= 0.0`, and used `max(val, space_val)` (`5..10+`) which forced throws into coverage.
- **Fix:**
  - Switched threat checks to `paired.opponents(view, tracks)` and receiver projection to `turnovers.projected(mate, view, lead_s)` when `projected_beliefs` is enabled.
  - Capped quick-game distance to `QUICK_MAX_DIST_M = 22.0 m` and used full crisp `pass_target` speed (capped at `48.0 m/s`).
  - Added projected catch-point separation gate (`aim_sep >= 2.6 m`), tightened `arrival_clearance >= 1.35 m` and `RB.lane_margin >= 1.1 m`, and valued `quick_pass_option` on `val + 0.65 + 0.10 * min(3.0, aim_sep - 2.6)`.
- **Result:** 5-spot pooled `QUICK` interceptions drop from `22%` (R4) to `5.8%` (`10.0%` vs `FREE`, `5.0%` vs `MAN`, `2.5%` vs `BASE_ZONE`), while `QUICK` scoring rises from `0.53` to `0.72` pts/drive (`1.00` vs `MAN`, `0.85` vs `BASE_ZONE`).

## Files Modified (Whole Drop-In Files against `cb01aba`)
- `native/port.py`
- `native/contact_layer.py`
- `native/play_options.py`
- `native/prism_core.py`
- `native/rulebook/test_rb344_blocking.py` (24/24 tests passing, including 4 new Round 5 tests)
- `DESIGN_ROUND5.md`
