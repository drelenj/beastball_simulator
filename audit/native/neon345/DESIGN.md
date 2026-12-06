# RB-3.44 + RB-3.45 Design: Blocking Fixes (Part A) & Contact-Decision Layer (Part B)

## 1. Switches & Zero-Impact Guarantee
- Existing RB-3.44 switches: `sustained_block`, `lane_plays`, `lane_reading`, `quick_game`
- New RB-3.45 switch: `contact_layer` (registered in `native/ladder.py:SWITCHES`, default **OFF**)
- With all five switches OFF, zero new paths execute and all existing match trace/state hashes stay byte-identical.

---

## 2. Part A — Blocking & Quick-Game Fixes

### A1. Test Harness Fixes (`native/rulebook/test_rb344_blocking.py`)
- `_step_contest` now integrates finite defender acceleration (`defender.vx += (dx/dist)*accel*dt`) rather than resetting velocity to 8 m/s every tick, so drive-back momentum accumulates properly.
- `test_quick_game_routes_offered_and_chosen_over_congested_carry` supplies `individual_ratings=()` and `own_skills=()` on the fake view and checks offered/chosen counts (`5/5`).
- `test_identical_hashes_with_all_switches_off` steps two `MatchDriver` instances 40 ticks and compares `port.trace.hexdigest()`.

### A2. Why `QUICK` Barely Passed & Fix (`native/play_options.py`)
- **Cause:** `RB.pass_value()` for a 5–8 m quick pass returned ~`2.6 + 0.9 = 3.5`, while `RB.carry_value()` in open field right after a snap returned `8.0–11.0` (`CARRY_BASE + 0.6 * free_run_m`). `quick_pass_option` was offered and lost to `carry` almost every time.
- **Fix:** `quick_pass_option` now evaluates the open receiver's own forward `free_run_m` on the **exact same `CARRY_BASE + CARRY_FREE_W * rec_free` scale** (`+ 0.18 * gain + 0.85` rhythm + `0.15 * min(4, sep - 2.0)`), with `QUICK_MIN_OPEN_M = 2.0 m`. When a `QUICK` receiver breaks into cleaner space than the carrier's swarm, the quick pass beats carrying cleanly inside `prism_core.Menu`.

### A3. One Push Model, Not Two (`native/substrate.py`, `native/rulebook/handoff_block.py`)
- `HandoffBlock` exposes `match.native_sustained_block_pair = self.owns_pair`.
- In `native/substrate.py` (gated by `'sustained_block' in config.rb333`), `player_contacts()`'s `else:` off-ball shove branch skips any pair where `self.native_sustained_block_pair(a.id, b.id)` is True—guaranteeing each opposing pair is resolved once.

### A4. Engagement Length & Equal-Player Balance (`native/rulebook/handoff_block.py`)
- **Cause of 21% `overpowered` between equal median players:** `f_blk` multiplied by raw `cos(angle)` (`~0.75` at a slight angle) while `f_def` used `1.0`, yielding `ratio = 0.75 / 1.75 = 0.428 < 0.45`.
- **Fix:** Squared-up leverage scaling (`leverage = min(1.0, raw_align / 0.72)` so a blocker within ~44° delivers full push), symmetric stalemate band `[0.42, 0.56]`, and `SUSTAINED_HOLD_SLACK_M = 0.75 m` so a single C3 elastic bounce doesn't terminate an active engagement.

---

## 3. Part B — Contact-Decision Layer (`native/contact_layer.py`, `prism_core.py`, `handoff_block.py`, `substrate.py`)

All four decision groups are pure belief-only option builders surfaced through `prism_core.Menu.choose` (`ERROR_WIDTH = 0.75 * (1 - r)`), universal across all athletes with zero position constants:

| Component | Menu & Rating Owner | Options & Physics Coupling |
| :--- | :--- | :--- |
| **B1. Carrier Contact** | `carrier` menu, owner **`'evasion'`** (matches owner's Evasion family for carrier contact reads) | `DODGE` (lateral cut away from threat; Agility + ETA), `RUN_THROUGH` (momentum/Strength/Balance ratio vs estimated threat mass; when held, `1 - load`), `BRACE` (secures ball; reduces C3 strip hazard to **0.35×** in `substrate.py`). Scaled directly off the carrier's current `carry_anchor` so it never biases carry vs pass/shoot. |
| **B2. Defender vs Carrier** | `defense` menu, owner **`'takedown'`** | `CONTAIN` (`contact='wrap'`, routes to kernel `c3_contain`; favored by help within 7 m, sideline pin <= 8 m, or stronger carrier), `DRIVE` (`contact='takedown'`; favored by Strength/size/Tackling or isolated carrier), `HIT_STICK` (`contact='hit_stick'`, **no grip** — `native_wrap_authorized` stays False; `resolve_contact_layer()` applies momentum shock + `c3_add` balance load at closing speed >= 2 m/s). |
| **B3. Defender vs Blocker** | `defense` menu, owner **`'defending'`** | `SHED` (`rip` / `swim` / `spin`, tangent aim `±2.2 m` around blocker's carrier-side shoulder; boosts `handoff_block._drive_sustained` lateral shed speed by `1.25× / 1.38× / 1.32×`), `FIGHT_THROUGH` (`bull_rush`, `1.12×` defender drive force when stronger), `DISENGAGE` (re-route wider when double-teamed/outmatched). |
| **B4. Off-Ball Hand-to-Hand** | `support` (**`'playmaking'`**), `defense` (**`'defending'`**), loose/air pursuit (**`'live_ball_pursuit'` / `'in_air_ball_pursuit'`**) | `PUSH` (legal upper-body shove, `0.09 s` impulse), `STAB` (crisp `0.05 s` hand punch), `HIP_JOCKEY` (side-by-side ball contest positioning), `AVOID` (slip around). `resolve_contact_layer()` enforces `contact_legal(actor, target, 'block', reach=False)` (never gripping/pulling, never on protected Keepers/frozen players); knock-downs occur only when `c3_add` balance load crosses `1.0`. |

---

## 4. Assumptions & Lab Measurements
- **Assumptions:** `MatchDriver` accepts `RulebookPort` directly and exposes `.advance()` (matching `native/run.py`); `car.native_intent.contact` is retained through `c3_holds_kick` for `brace` strip reduction.
- **Lab metrics to track (`BLOCK` / `LANE_IS` / `LANE_OS` / `QUICK` vs `FREE` / `MAN` / `BASE_ZONE`):**
  1. Engagement median duration (target `400–800 ms`), equal-player `stalemate` vs `overpowered` share, and `shed` outcome rate (target `15–30%` on agile defenders, up from `0.1%`).
  2. `QUICK` first-play pass rate in `<1.5 s`, completion rate, and points/drive vs `FREE` swarm and `MAN`.
  3. Contact-layer telemetry: `CONTAIN` vs `DRIVE` vs `HIT_STICK` mix, broken-tackle rate, strip rate on `BRACE`, `offball_contact` count, and **zero** illegal `noncarrier_grip` fouls.
