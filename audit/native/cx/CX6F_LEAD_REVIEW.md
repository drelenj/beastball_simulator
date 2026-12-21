# CX-6F lead review (catching, dives)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6f` @ 0896b4bf · part 2 v2.6, part 3a v1.1 written after this review.

## Verdict
**Recommend ACCEPT.** Scheduled commitment and moving hands work; conditional catching is right when the hands are at the ball (C-catch 86.58% expected, 86.59% observed over 458,752 trials; 5 of 112 cells beyond 2 SE, pooled and per state within); dives 21.7 → 6.2 per play; head incidents fell sharply (teammate 858 → 98, opponent 251 → 89, flagrant 169 → 65). Codex's three engineering choices are accepted (one-frame preparation margin; open capture between active palms; dive recovery priced from possession value per Drive Clock second, interim until DRILL).

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision and contact signatures byte-identical; no Python files changed.

## Lead reading: why passes still are not caught
The catch law is not the problem. The hands are not where the ball goes: P1 hand contacts in only 54 of 1,429 set-and-sighted trials even with body collisions switched off; live palm gaps 0.25–2.85 m against a 0.20 m window; the Keeper's fused forecast error is still 1.74 m. The common factor is the athlete's estimate of the ball's path. Part 3a said the belief is the flight law applied to "his noisy estimate of its state", which an implementation can read as the latest snapshot: then velocity noise alone (about 3 m/s σ on a 35 m/s ball at Clarity 0.7) puts the predicted arrival about 1 m off at 0.3 s out. Part 3a v1.1 makes it explicit: every athlete fuses all his sightings of a flight with a ballistic filter, so the error shrinks with every look and with closeness.

## Next
CX-6G: the PRISM 0 audit (part 3d) with catching first, including the perfect-belief control (M1) that separates perception from motor in one experiment, the ballistic filter (3a v1.1), chained and suspended plans (3c v1.3) and the lunge.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
