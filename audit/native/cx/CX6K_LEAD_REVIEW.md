# CX-6K lead review (frozen defence, gaze range, Archer draw, decision logs)

Lead: Claude · 20 Dec 2026 · delivery `codex/cx-6k` @ ee789114 · part 3c v1.5 written after this review.

## Verdict
**Recommend ACCEPT.** The frozen defence is fixed (defenders moving > 1 m in the first 1.5 s: 30% → 99.98%; median 0.2 → 10.4 m), backs turned 3,129 → 304, the snapper collision is gone, Archers now release (162 arrows), tackles 11 → 31, completions 6/69 → 12/87, and every replay carries gaze and the decision log. The owner gates are further away on head contact, and the decision log shows why.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision signature byte-identical; no Python files changed. Replays converted into the lead viewer (artifact; source in `lead_tools/viewer/`, converter `convert_replays.py`).

## What the decision log shows (12 replays, 3,753 consecutive decision pairs)
1. **Players dither.** Intent changes on 50% of consecutive decisions (about 2.6 changes per player-second). Defenders who mark switch to a different man on 58% of mark-to-mark decisions (306 of 527); blockers flip between run and block (230). In 844 of 3,703 decisions a listed alternative was worth > 0.05 EP more than the choice. Cause in the spec (lead): a valuation error of σ_d 0.15 EP at 0.7 redrawn with a 0.38 s correlation time, against a switching hysteresis of 0.03 EP: noise alone flips choices. Part 3c v1.5: errors belong to an option's identity with a 1.0 s correlation time; the switching margin adds 0.5 σ_d and, for a defender, the value of the man he would leave; mark switches are signalled.
2. **Dithering drives the head-contact explosion** (opponent flagrant 54 → 421, teammate 215 → 1,100): eleven moving defenders re-picking men every 0.2 s cross each other's paths, and blockers abandon and resume blocks.
3. **Archers: 162 arrows, 0 freezes.** 145 arrows resolved without one hit; with Bow Accuracy at 0.7 and the 20–80% hit band that is a bug in aim, target forecast, arrow–body collision or freeze registration.
4. Catching fell to 60.4% at the p50 body; expanded D3 misses catch, drop and pass boundary.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
