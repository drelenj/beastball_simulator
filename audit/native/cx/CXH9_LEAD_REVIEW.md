# CX-H9 lead review

Lead: Claude · 24 Dec 2026 (UTC) · Codex `codex/cxh-9` @ af0991693 (CI green) · lead final `claude/cxh9-final` @ e1dda6a37 (CI not run; local CTest 12/12, 103 replay files verified).

## Reproduced
PL1 920000 to 950000: 267/288. Unused 1120000 to 1150000: 261/288. TL1 at 920000: 230/336. The match ball is in, and every passing start throws.

## Two lead changes
**1. The tackling gain was carriers running worse.** a7af3c261 credits a lone carrier with an open run. Undoing only that line:

| TL1 tackles, of 336 | Carry price on | Off |
|---|---:|---:|
| 920000 | 230 | 179 |
| 1020000, unused | 218 | 161 |

Goals fall from 299 to 215 of 672 with it on. No defender changed. The credit applies again only when a team-mate is available. Two prices for one carry remains a known inconsistency, to be solved without making carriers worse.

**2. Both receivers chased one ball.** An uncalled team-mate valued letting the pass go as losing it. Now, if he heard it called to another man who will probably reach it, he leaves it. Same launches, open 3v2:

| | Codex | Lead final |
|---|---:|---:|
| 1020000 to 1110000: intended man catches, of 202 throws | 89 | 103 |
| 2520000 to 2610000, unused, of 201 | 78 | 96 |
| Untouched, both banks | 107 | 104 |
| PL2 at 320000 and 330000, of 288 | 210 | 233 |

## Final build
PL1 at 1120000 to 1150000 261/288; TL1 179 and 161; TL2S at 1700000 240/336 (Codex 252, his ball control 226); solo 400/400. Not rerun: 960 passes, T2, CPU.

## Open
- Open 3v2 forecast 84%, caught 49% (403 throws). It is flat: 80 to 85% at every distance and arc, except lobs 95%.
- 320 of 403 open throws travel 20 m or more.
- In 60 of 403 the intended man never tries for the ball; 58% of those are untouched.
- Free 5 m passes fell from 88 to 72 of 96 (Codex).

## Acceptance
Pending DreLen.
