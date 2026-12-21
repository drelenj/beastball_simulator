# CX-6J lead review (fitted expectations, palms, joint avoidance, replays)

Lead: Claude · 19 Dec 2026 · delivery `codex/cx-6j` @ 1275a61e.

## Verdict
**Recommend ACCEPT.** Fitted expectations work (6 of 7 live outcomes within 2 SE, goal forecast 30.6% vs 30.3%), tackles rose 2 → 11, palms and replay export are in. The owner gates are still missed. The replays changed the diagnosis.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision and contact signatures byte-identical; no Python files changed. Replays scanned with `lead_tools/replay_scan.py` and drawn with `lead_tools/replay_tracks.py` (`cx6j_tracks.png`).

## What the replays show (12 clips)
1. **The defence stands still.** Median distance moved by a defender over the whole play: 0.0–0.9 m in 11 of 12 clips; only 1–5 of 11 defenders move more than 1 m, though a 0.7 athlete covers about 10 m in 1.5 s. The offensive line walks 2–4 m and stops.
2. **Plays are over in 0.7–2.3 s.** The snap receiver, 5 m behind the line, shoots within about 0.4–0.9 s in the shot clips, unpressured.
3. Those two facts explain most tables: no pressure, so instant shots; no pursuit, so almost no tackles; standing bodies plus a few rushers produce the head incidents near the ball.
4. Nothing in the engine holds players behind the line (no snap-hold rule in code), so the stillness is chosen: hold, mark or zone valued above moving. Whether that is a value bug, a stale prior, a motor stall or a rational answer to an instant shot must be traced per defender.
5. Smaller checks: no teleporting (max speed 13.1 m/s, below top speed), no facing flips, no reversals; one clip with two players closer than 0.5 m.

## Lead decision
Next block puts the frozen defence first; catching and head contact continue behind it.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
