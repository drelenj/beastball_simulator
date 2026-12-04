RB-3.42c — Archer-only DRILL corrections (config for a soak)

ROLE AND RULES
Same as RB-3.42 (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no keep judgements, canon and standing principles unchanged).

BASE
codex/rb-3-42c-archer from codex/rb-3-42b-refit @ 66434d43bd75c2ab932dd6affdf7dfd9eb641a84.

WHY
League soaks of the refit (lead review): FINAL2_D2H and FINAL2_D2P are both not kept. The well-supported result is the Archer side of D2-H (holdout +0.077 ± 0.026 points per decision). The carrier side of D2-H produced a large 3-point -> 4-point swap from a few small cells and is not supported. The lead needs a soak of the Archer corrections alone.

TASK
1. Add a per-stage enable to the drill_v2b runtime (carrier, archery), default both on so FINAL2_D2H / FINAL2_D2P are bit-identical to 66434d4.
2. Add config FINAL2_D2HA = FINAL2 + drill-v2b in hand units (D2-H) with ONLY the archery stage enabled; carrier decisions use hand values exactly as FINAL2 (no scale, no cells), and the Archer's mid-draw continuation uses the corrected value as in RB-3.42a Fix 2. Same artifact drill-v2b.json (SHA 49fe6ccb...), no refit.
3. Play Garvian Guardians vs Ala Apex seed 1 on FINAL2_D2HA; record score, trace, state, config digest in audit/native/drill2/identities.json.

GATES
a) Full suite; b) legacy rows; c) FINAL2 57-117 trace 06cf5d64f966..., C6A 97-112, C6B 41-117, D2H 59-125 trace 48ac9105..., D2P 83-148 trace b806d82b... all unchanged; d) a unit test that with the archery stage disabled and carrier disabled the runtime equals FINAL2 decisions exactly on 200 recorded menus; e) firewall test.

DELIVERY
Push codex/rb-3-42c-archer with code, references and checkpoint; OWNER BRIEFING first. No soak; the lead runs it.
