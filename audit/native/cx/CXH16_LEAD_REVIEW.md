# CX-H16 lead review

Lead: Claude · 25 Dec 2026 · Codex `codex/cxh-16` @ 44c4769e2 · lead final `claude/cxh16-final` @ 4ec255552. Status: IMPLEMENTED, TESTED. CTest 13/13, Keeper table unchanged. CI not run on the lead branch.

## 1. Defenders lost the carrier
Codex reported defenders marking the man with the ball. The code excludes marking the carrier, so they did not believe he was the carrier. Traced on 48 starts, 0.8 to 4 s after a catch: of 1,606 defensive decisions while he still held it, 978 had the right carrier. The rest had nobody or the wrong man. Median error in the believed ball position in those cases: 9 m.

The carrier's body hides the ball. The event that announces a catch lasts one millisecond, so almost nobody saw it. Memory then kept flying the old pass.

Fix: anyone who can see a man's upper body can see whether he is carrying (the existing pose). If the ball itself is hidden, it is placed with him and travels with him until it is seen apart from him. Two narrower attempts of mine changed nothing: carrying the ball along only after it had been seen in his hands, and using the one-millisecond catch event.

## 2. A landed ball is loose
Codex's recovery pricing applied only to a ball rolling flat. A bounce rises to 3 m and lasts seconds, and during it defenders 2 m away stayed on their men. A player now remembers having seen the ball come up off the turf, until it gains energy or someone is seen to throw or secure it. Alone this did little (nobody recovered 20 of 42, as before).

## Result
Chosen on 96 starts at 98000000. Confirmed on 240 others (99000000 to 99900000), paired against Codex's build:

| | Codex | Lead final | Difference |
|---|---:|---:|---:|
| Decisions 0.8 to 3 s after a catch that go for the carrier | 39% | 56% | |
| Same, marking or zoning the carrier | 20% | 11% | |
| Goals after a catch | 48 of 120 | 32 of 115 | |
| Value to the offence per start | 1.23 | .73 | -.500 ± .484 |
| Goals per start | .258 | .196 | -.062 ± .075 |
| Intended catches per start | .496 | .475 | -.021 ± .069 |

81 starts were caught in both: goals 30 and 23, -.086 ± .155. So the fall in value is established, narrowly. Its split between fewer goals and other endings is not.

Other drills, same pair: TL1 172 and 180 of 336, TL2S 234 and 222 of 336 (-3.6 ± 6.3 points), T2 318 and 329 of 360, PL1 66 and 65 of 72, PL2 114 and 112 of 144, standing 928 and 921 of 960 (-0.7 ± 1.0), solo 400 of 400.

## 3. Nobody can bend down
`reach_plan` offers run, lunge, jump and dive. The hands hang from a fixed shoulder, so on his feet a player cannot reach the turf. Of 16 pickups that took over 0.4 s on 96 starts, 12 were dives, and 11 of those plays ended at once with him on the ground. In 98000001 a defender stayed within about a metre of the ball for over a second and never took it.

On the 240 fresh starts, lead final: 113 loose plays, offence recovered 63, defence 8, nobody 42; median 4.0 s to a recovery. Codex's build: 75, 3, 34 and 8.2 s. These numbers say little about the sport until players can pick a ball up.

## Codex's other results
Reproduced only in outline (loose balls slow and one-sided). Support, the rear pass (never chosen) and the pursuit angles were not tested separately by me.

## Not rerun
Jogging cards, CV1, Windows, hidden-information twins on the lead final.
