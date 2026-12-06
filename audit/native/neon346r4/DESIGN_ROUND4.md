# RB-3.46 Round 4 — Fixes for D1 (Lone Breakaway), D2 (QUICK OOB) & D3 (Pass Suppression)

Whole drop-in files against `b0066c9` (`codex/rb-3-46-contact @ fd5155e`). All changes are gated behind the existing switches (default OFF); zero illegal-contact fouls; switches-OFF behaviour and hashes unchanged.

## 1. Fixes Implemented

### D1 · Lone Breakaway vs. Archer Draw
- **D1(a) Observable Archer draw (`native/port.py`, `native/contact_layer.py`, `native/prism_core.py`):**
  - When `contact_layer` is ON, `port.observe()` adds an opposing Archer's ID to `frame.visible_windups` during the late-draw/aim window (`draw_ready - 250 ms <= now < due`, within `70 m`) strictly when the Archer is inside the field player's visual cone (no RNG consumption; untouched when OFF).
  - `archer_draw_response_options()` surfaces belief-only options through `prism_core.Menu.choose` (quality-scaled by `evasion` / `playmaking`):
    - `contact:archer_cut`: jinks perpendicular to the Archer's line of fire against the carrier's current lateral velocity (breaking the Archer's lead calculation without cutting into the sideline).
    - `contact:archer_handoff:<mate>`: quick handoff to an escorting teammate within `2.8 m` (breaks target lock with zero interception risk).
    - `contact:archer_pass:<mate>`: led pass to a clearly open teammate (`sep >= 2.8 m`, `margin >= 1.0 m`, well inbounds) valued mildly above natural `RB.pass_value`.
- **D1(b) Sustained blocker release (`native/rulebook/handoff_block.py`, `native/play_options.py`):**
  - Both `HandoffBlock.current()` (true state) and `directive_option` for `play:BLOCK` (belief tracks) release a sustained blocker once the carrier is past the block point (`attack_sign * (carrier.x - blocker.x) > 4.0 m` or `dist > 9.0 m`), freeing blockers to escort, take handoffs, and cover loose balls.

### D2 · QUICK Out of Bounds (`native/play_options.py`, `native/prism_core.py`)
- **Root cause:** With `projected_beliefs` off in `FINAL2_K10`, `quick_pass_option` aimed at stale `(mate.x, mate.y)` and `passing()` threw a `53.4 m/s` `fast` rocket with `wait=0`, arriving `1.81 m` behind the moving receiver (outside `1.11 m` reach) and sailing untouched across the sideline.
- **Fix:** `quick_pass_option` now leads the moving receiver using belief velocity `(mate.vx, mate.vy)` over `release_time_s + dist / speed`, caps short quick-pass speed to a catchable `24–36 m/s` dart (`technique='quick_led'`), checks `arrival_clearance` on the led aim, and `prism_core.passing()` preserves the led aim/speed.

### D3 · Pass Suppression (`native/play_options.py`, `native/contact_layer.py`)
- **Root cause:** `lane_reading_option` inflated `Option.value` by `+1.0` to `+1.9` above `RB.carry_value` via `LANE_WIDTH_WEIGHT`, and `carrier_contact_options` stacked `+0.75` to `+0.85` on top of `carry_anchor`, outbidding open passes.
- **Fix:**
  - `lane_reading_option` uses `_corridor_clearance` only to rank candidate rays and sets `Option.value` to `RB.carry_value(view, opps, aim) - detour_cost` (with a small `+0.12` tie-break only on open called `LANE_CARRY` lanes).
  - `carrier_contact_options` normalizes `{DODGE, RUN_THROUGH, BRACE}` so the best contact style sits at `carry_anchor + 0.05` (`+0.20` when held), preserving exact relative ordering and rating-scaled quality without suppressing open passes.

## 2. Live Lab Verification (`R-50`, seeds 1–6 N & M = 12 drives/cell; `QUICK` seeds 1–8 N & M = 16 drives)

| Cell (`R-50`) | OLD pts | NEW pts | OLD pass | NEW pass | OLD ffum | NEW ffum | Contact fouls |
|---|---:|---:|---:|---:|---:|---:|---:|
| `BLOCK / BASE_ZONE` | 1.00 | **2.00** | 0.50 | 0.25 | 0.17 | 0.42 (was 0.83) | 0 |
| `BLOCK / MAN` | 1.08 | 0.67 | 0.25 | 0.08 | 0.17 | 0.33 | 0 |
| `FREE / MAN` | 0.00 | **0.33** | 0.25 | **0.25** | 0.17 | **0.17** | 0 |
| `BLOCK / FREE` | 0.33 | **1.00** | 0.50 | **0.58** | 0.17 | **0.17** | 0 |
| `FREE / BASE_ZONE` | 1.58 | **2.00** | 0.75 | 0.25 | 0.33 | **0.33** | 0 |
| **Shared-cell mean** | **0.80** | **1.20** | — | — | **0.20** | **0.28** | **0** |

- **`QUICK / FREE` (16 drives):** OOB rate **`79% → 12.5%`**, first-play metres **`-3.3 m → +13.5 m`**, `2.12` passes/drive, `0` contact fouls.
- **`native/rulebook/test_rb344_blocking.py`:** **20/20 tests passed** (unit + live engine).
