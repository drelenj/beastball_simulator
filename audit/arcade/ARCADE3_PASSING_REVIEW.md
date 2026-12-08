# Arcade-3 passing review ("hot potato")

Lead: Claude · 8 Dec 2026 · arcade main @ 81de533 (arcade-3) · 8 AI-vs-AI games per arm, seeds 1000–1007, same pairings

| Per team-game | Live arcade-3 | Prototype fix | Simulator FINAL3_K10 |
| --- | ---: | ---: | ---: |
| Pass attempts | 1,120 | 637 | 250 |
| Passes per possession | 6.9 | 3.9 | 2.1 |
| Handoffs | 94 | 45 | — |
| Interceptions thrown | 56 | 26 | 27 |
| Drops | 136 | 60 | — |
| Shots | 69 | 105 | — |
| Points | 118 | 99 | 91 |
| Possessions | 163 | 164 | 118 |

Live arcade, 4 games instrumented at each release: median hold before passing 0.55 s; 91% of passes within 1 s of receiving the ball; 60% of passes gain under 2 m (sideways or back); 22% thrown with no defender within 8 m.

Causes (src/engine/ai.ts carrierThink / passOptions):
1. Carrying is valued at the spot where the carrier stands, not where open space lets him get to, so any teammate slightly ahead looks better.
2. Every teammate is a separate option in one noisy menu against one carry option: the best of ten noisy pass values beats one noisy carry value by luck alone (a lean toward passing that grows with the number of teammates, i.e. a tendency).
3. The receiver's spot is judged with defenders frozen where they are, ignoring that they close in while the ball flies and he gathers it; a teammate with a clear line looks open, gets the ball, gets closed down, and swings it back.

Prototype (ARCADE3_PASSING_FIX.diff): (1) value carrying at the spot reachable through the open lane ahead (70% of the free run, up to 12 m); (2) pick the pass target first, then one pass option competes with carry, shoot and goal; (3) judge the receiver with perceived opponents moved toward him at 70% of their top speed for the pass time (flight + 0.35 s gather). All three use only what the carrier perceives and the existing rating-scaled menu error.

Still open after the prototype: passes per possession 3.9 vs the simulator's 2.1; 44% of passes still within 0.6 s of receiving.
