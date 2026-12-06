# RB-3.45 Round 3 — Live-Engine Fixes, Calibration & Decision Telemetry

All fixes were diagnosed and verified directly against the runnable `claude/neon-blocking` (`7a47b2a`) engine using `audit.native.lab43.run` and `native/rulebook/test_rb344_blocking.py`.

## 1. Root Causes Found & Fixed

1. **`native/substrate.py` (Lead fix kept & guarded):**
   - The `contact_layer` brace strip-multiplier patch now branches on `config.rb3_carrier_moves_enabled`: when enabled it chains onto `lam*=self.rb318_strip_multiplier(car,end_ms)`; when disabled it anchors directly on the kernel line `else:hd['pin_now']=0.`. Verified via `test_substrate_contact_layer_builds_without_carrier_moves`.
2. **A2 (`QUICK` barely passing & going `-3.3 m` with `contact_layer` on):**
   - Live tracing showed `quick_pass_option` returned `None` on every call because all four wide-open flat/slant receivers (`sep = 6.4–7.0 m`, `margin = 2.5–3.3 m`) were rejected by RB-3.19 `A4` (`pass_exit_s < 1.0`) at `56.4 m/s` throw speed.
   - `native/play_options.py` now checks `PASS_MIN_M <= dist <= PASS_MAX_M`, `arrival_clearance >= 0`, and receiver boundary margin `>= 6.0 m` for short quick routes when `RB.pass_value` is vetoed solely by `A4`.
   - `native/contact_layer.py` `carrier_contact_options` tightens `CONTACT_HORIZON_S` to `0.42 s` (`d <= 2.1 m`) and keeps `dodge_aim` advancing upfield so carriers don't drift behind the line.
3. **B3 (Sheds `~0` in live play):**
   - `_drive_sustained` read `self.sustained.get(key)`, which was `None` during initial contact frames before `update_blocks` ran, dropping early shed progress; and `SHED_CLEARANCE_FRAC = 0.85` required `~720 ms` of excess lateral speed against median `250–350 ms` engagements.
   - `native/rulebook/handoff_block.py` now lazily initializes `self.sustained` in `_drive_sustained` (and uses `setdefault` in `update_blocks`), sets `SHED_CLEARANCE_FRAC = 0.55` (half-shoulder clearance) and `SHED_TECHNIQUE_BOOST = {'rip': 1.38, 'swim': 1.52, 'spin': 1.45}`.
   - `native/contact_layer.py` now surfaces all three shed techniques (`contact:shed:rip`, `contact:shed:swim`, `contact:shed:spin`) plus `contact:fight_through` (`bull_rush`, rebalanced so it competes on equal/strong matchups) and `contact:disengage`.
4. **B2 (`HIT_STICK` = 0 in live play):**
   - `CONTAIN` received `+0.90` whenever 2 teammates were within `7.0 m` (almost always in 11v11), crowding out `DRIVE` and `HIT_STICK`, and `ENGAGE_RANGE_M = 2.6 m` triggered after defenders had already decelerated.
   - `native/contact_layer.py` raises `ENGAGE_RANGE_M = 4.2 m`, tightens `HELP_NEAR_M = 4.5 m` (`+0.25` per nearby mate), and lowers `HIT_STICK_MIN_CLOSING_MPS = 4.0 m/s`. `handoff_block.py` raises `HIT_STICK_RANGE_M = 2.0 m` and `closing >= 1.8 m/s`. `native_wrap_authorized` remains `False` for `contact='hit_stick'` (no grip).
5. **B4 (Off-ball contact flooding `80–122/drive` & replacing blocking):**
   - `offball_hand_options` scored `1.55–2.09` against `support (1.0)` and `block (1.30)` for every adjacent pair, directly outbidding `RB.choose_block` and collapsing `FREE` engagements from `16` to `1.8`.
   - `native/contact_layer.py` + `native/prism_core.py` now suppress `offball_hand_options` when a `block` / `play:BLOCK` / `play:LANE_*` option is present, require path obstruction (`align >= 0.35`, `reach <= 1.65 m`) for `contest=False` or ball proximity (`<= 5.0 m`) for `contest=True`, center values around `base_value`, and raise `OFFBALL_COOLDOWN_MS = 850 ms`.
6. **B1–B4 Decision Telemetry (`contact_decision`):**
   - `native/prism_core.py` records `record['contact_decision']` whenever any `contact:*` option is offered (`domain`, `chosen`, `offered` dict of `{label: value}`, `top_other`, `top_other_value`).
   - `native/run.py` emits `contact_decision` (`rule='RB-3.45'`, `actor=pid`, `team=view.team`, `**record['contact_decision']`). Emits zero events when `contact_layer` is OFF.

## 2. Live Lab Verification (`R-50` vs `FREE`, seeds 1–8, all 5 switches ON)

| Play | First-play m | Pts/drive | Passes/play | Block eng/play | Median eng | Sheds | Off-ball/drive | Hit-sticks | Fouls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BLOCK` | 28.7 | 0.00 | 0.00 | 20.1 | 250 ms | 4 | 34.5 | 6 | 0 |
| `FREE` | 10.1 | 0.25 | 0.12 | 16.1 | 300 ms | 3 | 22.9 | 11 | 0 |
| `LANE_IS` | 12.7 | 0.00 | 0.25 | 36.0 | 300 ms | 15 | 26.6 | 10 | 0 |
| `QUICK` | 5.8 | 0.00 | 1.00 | 1.8 | 300 ms | 2 | 5.5 | 1 | 0 |

B1–B4 `contact_decision` offered vs chosen across all 32 drives:
- **B1 (`carrier`):** `brace` 95/485, `dodge` 43/323, `run_through` 94/485
- **B2 (`defender_carrier`):** `contain` 133/385, `drive` 144/385, `hit_stick` 66/385
- **B3 (`defender_block`):** `shed:rip` 26/429, `shed:swim` 77/429, `shed:spin` 130/429, `fight_through` 34/429, `disengage` 162/429
- **B4 (`offball`):** `avoid` 236/2197, `offball_push` 206/2197, `offball_stab` 196/2197, `hip_jockey` 933/1676

## 3. Test Verification
- `native/rulebook/test_rb344_blocking.py`: **17/17 tests passed** (13 unit tests including fixed `prism_agent` + 4 live-engine tests covering switches-OFF determinism & zero telemetry, `substrate` build without `rb3_carrier_moves_enabled`, live `QUICK` passing, and live `BLOCK`/`FREE` sheds, hit-sticks, bounded off-ball contact, and B1–B4 telemetry).
