RB-3.45 — Adopt the 10 ft Keeper roster

ROLE AND RULES
Same as RB-3.44 (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no keep judgements).

BASE
codex/rb-3-45-keepers10 from the newest of codex/rb-3-44-keeper @ 6d9567b17a9ae4b2dd69bb19beab14a38853561d or codex/rb-3-43a-zone (if RB-3.43a has landed, base on it after merging RB-3.44's keeper44 code; say which).

OWNER RULING (CANON, 5 Dec 2026)
All league Keepers are normalized around 10 ft, keeping their exact ratings and their reach and mass ratios to height. The lead produced the workbook on branch claude/hp002-audit @ 7a9df43:
  audit/rosters/NBL_2026-27_Opening_Night_Rosters_ratings-0.4_overall-trials_keepers-10ft.xlsx  sha256 6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5
  audit/rosters/keeper_changes.json (old and new body values per Keeper)
Rule used: new height = 3.048 m + 0.20 m x (old - 2.2795) / 0.304 (league Keeper median and SD), so each Keeper keeps his place in the height order; range 2.79-3.634 m (9 ft 1.8 in - 11 ft 11.1 in), inside the engine limit 3.6576 m. Mass, arm span and standing reach multiplied by new/old height. Only the 58 KPR rows (All 712 Players and the team sheets) changed; no rating cell changed; Morphology/Physical Audit sheets keep the generated values (note added).

TASKS
1. Copy the workbook into the repo as audit/native/soak/ratings-0.4-k10.xlsx and make it the default roster for the soak runner, the lab median roster builder and run_match-style tools (keep the old workbook for historical references; a --book flag or config field selects it). Verify the sha256 and independently re-check: 58 Keeper rows changed, nothing else, ratings identical, mass/height, span/height and standing-reach/height ratios equal to the old ones within rounding.
2. Record new references on the new roster: FINAL2 Garvian Guardians vs Ala Apex seed 1 (score, trace, state, config digest) as the new soak preflight; keep the old FINAL2 57-117 reference as a historical row tied to the old workbook.
3. Generic Keepers (owner, 5 Dec 2026): every generic / median Keeper used by labs, sweeps and scenario tools stands exactly 3.048 m (10 ft 0 in), with mass, arm span and standing reach taken from the new-workbook Keeper medians' ratios to height. Report the values. (The new-workbook Keeper median height is 3.048 m by construction.)
4. Add config name FINAL2_K10 to audit/native/soak/run.py (FINAL2 behaviour on the new roster) so the lead can soak it with the existing soak workflow (workflow config input is free text on the claude/soak-config-input workflow).

GATES
a) Full suite; b) legacy rows (on the old workbook) unchanged; c) determinism of the new reference 1 vs 4 lanes; d) the workbook checks in task 1.

DELIVERY
Push codex/rb-3-45-keepers10 with checkpoint; OWNER BRIEFING first. No soak; the lead runs the league soak.
