# CX-6L lead review (decision persistence, arrows)

Lead: Claude · 20 Dec 2026 · delivery `codex/cx-6l` @ 9d1605b6 (diagnostic @ c8cd5375 kept for comparison).

## Verdict
**Recommend ACCEPT.** Both dithering targets met (non-event changes 0.41 per player-second; silent mark switches 0); floating hands back to 91.3% with the cause shown (changed throws, 12,600 paired rows reproduced exactly); arrows resolve against moving bodies through the flight; A1-arrow strike band rises with Bow Accuracy (361 → 2,766 freezes per 7,500 legal trials).

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision signature byte-identical; no Python files changed; replays loaded into the lead viewer.

## Where the live game stands after twelve behaviour blocks (CX-6C to 6L)
- **Passing in live play is not working:** 1 completion in 51, no intended receiver reachable. Passers favour throws that add "loose-ball value" (every one of 1,075 longer throws raised it): an incomplete pass is a live ball, and the EP table may overvalue loose states for the thrower's team (seeded from Python). Needs a calibration check of V for loose states against what follows in CX play before it is treated as a sport-design question.
- **Head contact:** opponent flagrant 0.69 per play, teammate 2.17 (targets 0.01, 0.02); 273 of 291 opponent flagrants come from cuts and avoidance. Avoidance needs a proper multi-body method (part 3c v1.6 names one).
- **Archers fire on decision noise:** mean release benefit 0.047 EP against an arrow price of 0.127; only 6 of 76 releases cleared the prices. The judgement error (0.15 EP at 0.7) is large against many small decisions; σ_d belongs in part 4 calibration.
- **Body catching 65.6%, calibration 4/7.**

Each block has fixed real faults, and each fix has exposed the next layer in an 11-a-side scramble, where causes interact. The lead proposes to the owner a ladder of small-sided scenarios with gates (see the reply of 20 Dec).

## Owner decision

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").

Owner ruling, 20 Dec 2026: catching and passing, and tackling, are the fundamentals to fix now; the head-contact gates are set aside for now (still measured and reported, not gating).
