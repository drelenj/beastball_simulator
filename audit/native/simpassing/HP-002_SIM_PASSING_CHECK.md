# HP-002 · Simulator passing check (does the arcade's hot-potato cause apply?)

Lead: Claude · 8 Dec 2026 · experiment branch claude/sim-target-first @ 51b3feb (FINAL3_K10 engine 78e5742 + switch `target_first`) · soak 47982492133 (210/210)

Question: the arcade passes ~7 times per possession, partly because every teammate is a separate noisy option against one carry option. The simulator's carrier menu has the same structure (one `pass:<target>` / `handoff:<target>` option per teammate). Does it bias the simulator?

Experiment: `target_first` picks the pass receiver and the handoff receiver first (same rating-scaled menu error), so one pass and one handoff option compete with carry/shoot. Switches-off reference unchanged (FINAL3_K10 70–105, trace 9c58d15d…). FINAL3_K10_TF reference 70–80, trace f380e5e6….

Result (per team-game, FINAL3_K10 → TF): passes 249.9 → 249.7; handoffs 155.1 → 153.9; points −1.3 (z −0.6); no measure moves beyond 2 SE. Passes per possession 2.12 → 2.11, handoffs 1.32 → 1.30. The option-count lean is not material in the simulator. Not recommended for adoption; branch kept as evidence.

Swarm cell (lab R-50 BLOCK v FREE, 16 drives): handoffs 260 → 217 (about 14 per drive either way). Cause is a separate rule: native/cognition_rb3.py offers a handoff to any teammate within reach whenever the carrier is pressured (or the receiver is clearly faster), valued like a short pass; nothing accounts for the receiver being just as pressured, so the ball circulates inside a contact cluster. League-wide this is 1.3 handoffs per possession.
