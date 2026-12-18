# CX-6C observation guide

From the repository root after building the Release target with CMake, run the following. Use empty output directories. The ordinary CTest run includes D10, B1, A1 and reduced drives. Its paired timing includes reference searches outside the fast timer. Run the separate fast invocation to measure without the reference workload.

```bash
ctest --test-dir build -R '^decisions$' --output-on-failure
python3 engine/tests/decision/report.py build/decisions --gate
decide() {
  build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt "$@"
}
CX_FAST_ONLY=1 CX_TRANSPARENT=1 CX_NO_STEER=1 decide build/pre plays
CX_FAST_ONLY=1 CX_NO_STEER=1 decide build/blocks plays
CX_FAST_ONLY=1 decide build/timed plays
python3 engine/tests/decision/diagnosis.py build/pre build/blocks build/decisions
```

* `pre/` has transparent bodies and original movement. `blocks/` enables both physical blocks and their delivery forecasts. The parent directory holds combined evidence. All three apply the opponent-only foul ruling. Each row uses the same seed, line, mirror and play call as its counterparts. The subsequent actions are free to differ.
* `shots.csv` uses 3D launch speed and horizontal distance to goal centre. All clocks after release are elapsed milliseconds. Flight ends at first player contact or the recorded outcome, including any bounce. Settled time includes live play after a deflection. Seen means the first delivered observation captured strictly after launch. Response means the first subsequently changed motor choice, target or heading. It does not establish cause. Minus one means no such observation by outcome. Action codes follow `Family` in `decision.hpp` (21 contest, 22 loose, 23 stay, 24 guard). Save means a Keeper touch with no goal, including secondary contacts. A non-goal alone does not establish a save. Actor and points follow the last offensive touch.
* `passes.csv` compares the nearest attempted hand segment centre (farther of two for a two-hand catch) with the capture window, through first touch or unclaimed landing. With no attempt the row describes the passive pose. Readiness margin subtracts the time required to set the hands. A non-attempt has no readiness claim even if that margin is positive. Relative speed uses receiver body velocity. The capacity column uses the part 2 modifiers. A missed window cannot be a lost grip roll.
* `incidents.csv` joins continuous milliseconds of head or neck overlap for an unordered pair across body parts and strike directions. The initiator mask uses bits 1 and 2 for lower and higher index. Only opponents can yield a flagrant. No evaluation removal. No penalty enforcement in this lab. `heads.csv` retains every segment verdict with actor IDs. Player indices 0–12 are team A and 13–25 team B, in slot order. Part numbers 0–9 are head, neck, upper torso, lower torso, hip, arm, forearm, thigh, shin and foot.
* `impulses.csv` reports the 20 largest applied positive athlete collision impulses. `head_forces.csv` reports the 20 largest head-contact witness estimates before pair resolution. These estimates can refer to different segments of one pair at the same instant. Do not sum them. Their companion distribution files report the full populations. Force in N is the average over one step, impulse in N·s, overlap in m, closing in m/s, effective masses in kg, support impulses in N·s. Every observation is checked against closing momentum with restitution and available support.
* The reduced drives use scripted motion and contact inputs with a live Archer on his own perception and decision clocks. Each starts with two seconds of decelerating approach, then uses the C8 wrap with controlled descent or the C9 punch. Carry the tackle count, ball spot and budgets forward. A strip ends this fixture at loose possession. A third tackle ends it on a turnover. There is no inferred recovery.
